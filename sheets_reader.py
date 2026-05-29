import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv
import os

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SHEET_ID = os.getenv("SHEET_ID")
WORKSHEET_NAME = "Refined"

def get_worksheet():
    creds = Credentials.from_service_account_file(
        "service_account.json",
        scopes=SCOPES
    )
    gc = gspread.authorize(creds)
    ws = gc.open_by_key(SHEET_ID).worksheet(WORKSHEET_NAME)
    return ws

def get_unprocessed_leads(ws):
    records = ws.get_all_records()
    unprocessed = []
    seen_emails = set()
    for i, row in enumerate(records):
        if not row.get("Status"):
            email = row.get("email", "").strip().lower()
            if email and email in seen_emails:
                mark_lead_drafted(ws, i + 2)
                continue
            seen_emails.add(email)
            lead = {
                "parent_name": row.get("full_name", ""),
                "child_name": row.get("what_is_your_child's_name?", ""),
                "child_age": row.get("how_old_is_your_child?", ""),
                "email": email,
                "phone": row.get("phone_number", ""),
                "campaign": row.get("campaign_name", ""),
                "_row_index": i + 2
            }
            unprocessed.append(lead)
    return unprocessed

def mark_lead_drafted(ws, row_index: int):
    headers = ws.row_values(1)
    if "Status" not in headers:
        ws.update_cell(1, len(headers) + 1, "Status")
        status_col = len(headers) + 1
    else:
        status_col = headers.index("Status") + 1
    ws.update_cell(row_index, status_col, "drafted")