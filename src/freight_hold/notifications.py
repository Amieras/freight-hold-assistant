from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import smtplib
from .config import SMTP_HOST, SMTP_PORT, SMTP_FROM, REVIEW_REMINDER_MINUTES
from .db import connect, audit

def send_reminder(to_address: str, ticket_id: int):
    msg = EmailMessage()
    msg["Subject"] = f"Freight Hold Assistant: ticket #{ticket_id} needs review"
    msg["From"] = SMTP_FROM
    msg["To"] = to_address
    msg.set_content(f"Ticket #{ticket_id} has a pending draft awaiting review. Sign in to the system to review it. No customer personal data is included.")
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=5) as smtp:
        smtp.send_message(msg)

def process_reminders(reviewer_email: str, supervisor_email: str):
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=REVIEW_REMINDER_MINUTES)).isoformat()
    with connect() as db:
        rows = db.execute("""SELECT id FROM tickets WHERE status='Pending review'
                             AND reminder_sent=0 AND created_at<=?""", (cutoff,)).fetchall()
        sent = []
        for row in rows:
            try:
                send_reminder(reviewer_email, row["id"])
                send_reminder(supervisor_email, row["id"])
                db.execute("UPDATE tickets SET reminder_sent=1 WHERE id=?", (row["id"],))
                audit("reminder-worker", "reminder_sent", row["id"])
                sent.append(row["id"])
            except Exception:
                continue
        db.commit()
    return sent
