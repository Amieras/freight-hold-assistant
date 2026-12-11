import streamlit as st
import requests
import os

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="Freight Hold Assistant", page_icon="🚢", layout="wide")
st.title("🚢 Freight Hold Assistant")
st.caption("Evidence-first shipment review | Human approval required")

if "token" not in st.session_state:
    st.session_state.token = ""
if "role" not in st.session_state:
    st.session_state.role = ""

with st.sidebar:
    st.header("Staff sign-in")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Sign in"):
        try:
            r = requests.post(f"{API}/auth/login", json={"username": username, "password": password}, timeout=10)
            r.raise_for_status()
            data = r.json()
            st.session_state.token = data["access_token"]
            st.session_state.role = data["role"]
            st.success(f"Signed in as {data['role']}")
        except Exception as exc:
            st.error(f"Sign-in failed: {exc}")
    if st.button("Sign out"):
        st.session_state.token = ""
        st.session_state.role = ""

if not st.session_state.token:
    st.info("Create the first admin through POST /auth/bootstrap, then sign in.")
    st.stop()

headers = {"Authorization": f"Bearer {st.session_state.token}"}
tab1, tab2, tab3 = st.tabs(["Shipment lookup", "Tickets", "Staff assistant"])

with tab1:
    ref = st.text_input("Job, B/L or container reference")
    if st.button("Find shipment"):
        try:
            r = requests.get(f"{API}/shipments/{ref}", headers=headers, timeout=60)
            r.raise_for_status()
            st.json(r.json())
        except Exception as exc: st.error(str(exc))

with tab2:
    if st.button("Refresh tickets"):
        try:
            r = requests.get(f"{API}/tickets", headers=headers, timeout=15)
            r.raise_for_status()
            st.session_state.ticket_rows = r.json()
        except Exception as exc: st.error(str(exc))
    for ticket in st.session_state.get("ticket_rows", []):
        with st.expander(f"Ticket #{ticket['id']} — {ticket['status']}"):
            st.write(ticket["message"])
            if st.button("Generate evidence-based draft", key=f"draft{ticket['id']}"):
                try:
                    result = requests.post(f"{API}/tickets/{ticket['id']}/draft", headers=headers, timeout=60).json()
                    st.json(result)
                except Exception as exc: st.error(str(exc))
            st.caption("Approval and sending are separate. Sending is intentionally disabled until the Telegram adapter is validated.")

with tab3:
    question = st.text_area("Ask about a procedure or historical case")
    if st.button("Search knowledge"):
        try:
            r = requests.post(f"{API}/assistant/ask", json={"question": question}, headers=headers, timeout=60)
            r.raise_for_status()
            st.json(r.json())
        except Exception as exc: st.error(str(exc))
