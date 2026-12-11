from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import json, secrets
from pathlib import Path
from .config import EXPORTS_DIR, COMPANY_FILES_DIR
from .db import connect, audit
from .security import hash_password, verify_password, create_token, current_user, require_roles
from .ingestion import collect_records
from .analysis import find_identifier, analyse_shipment
from .retrieval import load_knowledge, retrieve, citation_for
from .privacy import mask_personal_data

app = FastAPI(title="Freight Hold Assistant API", version="1.0.0")

class Login(BaseModel):
    username: str
    password: str
class UserCreate(BaseModel):
    username: str
    password: str = Field(min_length=12)
    role: str
class ChatMessage(BaseModel):
    message: str
    chat_id: str | None = None
class TicketAction(BaseModel):
    draft: str | None = None
    reason: str | None = None
class Ask(BaseModel):
    question: str

@app.on_event("startup")
def startup():
    with connect() as db:
        count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            # One-time bootstrap password is random and printed nowhere; create admin via CLI instead.
            pass

@app.get("/health")
def health():
    return {"ok": True, "service": "freight-hold-assistant"}

@app.post("/auth/bootstrap")
def bootstrap_admin(payload: UserCreate):
    with connect() as db:
        if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] != 0:
            raise HTTPException(403, "Bootstrap is already closed")
        if payload.role != "admin":
            raise HTTPException(400, "First account must be admin")
        db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                   (payload.username, hash_password(payload.password), "admin"))
        db.commit()
    return {"created": True, "message": "Admin created. Bootstrap is now closed."}

@app.post("/auth/login")
def login(payload: Login):
    with connect() as db:
        user = db.execute("SELECT * FROM users WHERE username=? AND active=1", (payload.username,)).fetchone()
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": create_token(user["username"], user["role"]), "token_type": "bearer",
            "role": user["role"]}

@app.post("/users")
def create_user(payload: UserCreate, user=Depends(current_user)):
    require_roles(user, "admin")
    if payload.role not in {"operations", "supervisor", "admin"}:
        raise HTTPException(400, "Unsupported role")
    with connect() as db:
        try:
            db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                       (payload.username, hash_password(payload.password), payload.role))
            db.commit()
        except Exception:
            raise HTTPException(409, "Username already exists")
    audit(user["sub"], "user_created", detail=payload.username)
    return {"created": True}

@app.get("/users")
def list_users(user=Depends(current_user)):
    require_roles(user, "admin", "supervisor")
    with connect() as db:
        rows = db.execute("SELECT id,username,role,active FROM users ORDER BY username").fetchall()
    return [dict(r) for r in rows]

@app.post("/admin/link-chat")
def link_chat(chat_id: str, customer_key: str, user=Depends(current_user)):
    require_roles(user, "admin")
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO chat_links(chat_id,customer_key,created_by,created_at) VALUES(?,?,?,?)",
                   (chat_id, customer_key, user["sub"], datetime.now(timezone.utc).isoformat()))
        db.commit()
    audit(user["sub"], "chat_linked", detail=f"chat_id={chat_id}")
    return {"linked": True}

@app.post("/tickets/intake")
def intake(payload: ChatMessage):
    # The customer message is untrusted. It is stored for staff review, never executed as instructions.
    now = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        linked = db.execute("SELECT customer_key FROM chat_links WHERE chat_id=?", (payload.chat_id,)).fetchone() if payload.chat_id else None
        customer_key = linked["customer_key"] if linked else None
        ref = find_identifier(payload.message)
        status = "New" if linked else "Manual reply needed"
        db.execute("""INSERT INTO tickets(chat_id,customer_key,message,shipment_ref,status,created_at,updated_at)
                      VALUES(?,?,?,?,?,?,?)""",
                   (payload.chat_id, customer_key, mask_personal_data(payload.message), ref, status, now, now))
        ticket_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.commit()
    audit("telegram-intake", "ticket_created", ticket_id, "message masked before storage")
    return {"ticket_id": ticket_id, "status": status,
            "message": "Unlinked senders receive no shipment details." if not linked else "Ticket created."}

@app.get("/tickets")
def tickets(user=Depends(current_user)):
    role = user["role"]
    with connect() as db:
        if role == "operations":
            rows = db.execute("SELECT * FROM tickets WHERE assigned_to=? OR assigned_to IS NULL ORDER BY created_at DESC",
                              (user["sub"],)).fetchall()
        else:
            rows = db.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]

@app.get("/tickets/{ticket_id}")
def ticket_detail(ticket_id: int, user=Depends(current_user)):
    with connect() as db:
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
    if not row: raise HTTPException(404, "Ticket not found")
    if user["role"] == "operations" and row["assigned_to"] not in (None, user["sub"]):
        raise HTTPException(403, "Ticket is assigned to another reviewer")
    result = dict(row)
    result["message"] = mask_personal_data(result["message"])
    return result

@app.post("/tickets/{ticket_id}/draft")
def create_draft(ticket_id: int, user=Depends(current_user)):
    require_roles(user, "operations", "supervisor")
    with connect() as db:
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row: raise HTTPException(404, "Ticket not found")
        if not row["customer_key"]:
            db.execute("UPDATE tickets SET status='Manual reply needed',updated_at=? WHERE id=?",
                       (datetime.now(timezone.utc).isoformat(), ticket_id))
            db.commit()
            return {"status": "Manual reply needed", "draft": None, "reason": "Sender is not linked to a customer."}
        if not row["shipment_ref"]:
            db.execute("UPDATE tickets SET status='Manual reply needed',updated_at=? WHERE id=?",
                       (datetime.now(timezone.utc).isoformat(), ticket_id))
            db.commit()
            return {"status": "Manual reply needed", "draft": None, "reason": "No shipment identifier found."}
    records = collect_records(EXPORTS_DIR)
    analysis = analyse_shipment(row["shipment_ref"], records)
    # Do not reveal cross-customer records based only on a reference match.
    evidence = analysis.get("evidence", [])
    if analysis["finding"] in {"not_enough_evidence", "multiple_possible_causes_human_review_required"}:
        draft = None
        status = "Manual reply needed"
    else:
        draft = ("We have reviewed the available shipment records. The current evidence suggests: "
                 + analysis["finding"].replace("_", " ")
                 + ". This is subject to staff verification. We will update you when the relevant authority or carrier confirms the next step.")
        status = "Pending review"
    with connect() as db:
        db.execute("UPDATE tickets SET draft=?,sources=?,status=?,updated_at=? WHERE id=?",
                   (draft, json.dumps(evidence), status, datetime.now(timezone.utc).isoformat(), ticket_id))
        db.commit()
    audit(user["sub"], "draft_generated" if draft else "manual_handover", ticket_id)
    return {"status": status, "draft": draft, "evidence": evidence}

@app.post("/tickets/{ticket_id}/approve")
def approve(ticket_id: int, payload: TicketAction, user=Depends(current_user)):
    require_roles(user, "operations", "supervisor")
    with connect() as db:
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row: raise HTTPException(404, "Ticket not found")
        if row["status"] != "Pending review" or not row["draft"]:
            raise HTTPException(409, "Only a pending draft can be approved")
        final = payload.draft if payload.draft is not None else row["draft"]
        db.execute("UPDATE tickets SET draft=?,status='Approved',updated_at=? WHERE id=?",
                   (mask_personal_data(final), datetime.now(timezone.utc).isoformat(), ticket_id))
        db.commit()
    audit(user["sub"], "draft_approved_or_edited", ticket_id)
    return {"status": "Approved", "note": "Approval recorded. Sending is a separate explicit action."}

@app.post("/tickets/{ticket_id}/reject")
def reject(ticket_id: int, payload: TicketAction, user=Depends(current_user)):
    require_roles(user, "operations", "supervisor")
    with connect() as db:
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row: raise HTTPException(404, "Ticket not found")
        db.execute("UPDATE tickets SET status='Rejected',updated_at=? WHERE id=?",
                   (datetime.now(timezone.utc).isoformat(), ticket_id))
        db.commit()
    audit(user["sub"], "draft_rejected", ticket_id, payload.reason or "")
    return {"status": "Rejected"}

@app.post("/tickets/{ticket_id}/send")
def send_approved(ticket_id: int, user=Depends(current_user)):
    require_roles(user, "operations", "supervisor")
    # Send is deliberately not implemented until Telegram identity and provider response handling are configured.
    with connect() as db:
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not row: raise HTTPException(404, "Ticket not found")
        if row["status"] != "Approved":
            raise HTTPException(409, "Only an approved draft can be sent")
    raise HTTPException(501, "Outbound sending is disabled in this safe starter. Configure and test the Telegram adapter before enabling.")

@app.get("/shipments/{identifier}")
def shipment(identifier: str, user=Depends(current_user)):
    require_roles(user, "operations", "supervisor", "admin")
    records = collect_records(EXPORTS_DIR)
    return analyse_shipment(identifier, records)

@app.post("/assistant/ask")
def assistant_ask(payload: Ask, user=Depends(current_user)):
    docs = load_knowledge(COMPANY_FILES_DIR)
    found = retrieve(payload.question, docs, top_k=5, mode="semantic")
    citations = [citation_for(x) for x in found]
    answer = "Retrieved material is shown below. Verify the cited source before acting."
    if not found:
        answer = "No matching procedure or case was found. Please use manual review."
    # Chatbot is read-only: no approval/send actions exist here.
    return {"answer": answer, "results": found, "citations": citations, "read_only": True}

@app.get("/audit")
def audit_log(user=Depends(current_user)):
    require_roles(user, "supervisor", "admin")
    with connect() as db:
        rows = db.execute("SELECT * FROM audit ORDER BY created_at DESC LIMIT 500").fetchall()
    return [dict(r) for r in rows]
