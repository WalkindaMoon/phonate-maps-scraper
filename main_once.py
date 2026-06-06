import json, os, smtplib
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, date
from email.mime.text import MIMEText

from scraper import scrape_sector, SECTORS
from validator import validate, deduplicate
from sheets_writer import get_existing_ids, append_rows, log_errors

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

def get_sheet():
    creds_json = json.loads(os.environ["GOOGLE_CREDENTIALS"])
    creds = Credentials.from_service_account_info(creds_json, scopes=SCOPES)
    client = gspread.authorize(creds)
    
    return client.open_by_key("1IC8gC-P_hqghWhtvwIc1Wf07rhdoB1vH95VWf2J9ypU/edit?gid=641455236#gid=641455236")

def week_label():
    today = date.today()
    return f"{today.isocalendar().year}-W{today.isocalendar().week:02d}"

def send_summary(summary):
    body = "📊 Weekly Maps Scrape Summary\n\n"
    for sector, s in summary.items():
        body += f"  {sector}: +{s['new']} new | {s['errors']} errors | {s['total']} total\n"
    body += f"\nWeek: {week_label()}"
    body += f"\nRun at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"

    msg            = MIMEText(body)
    msg["Subject"] = f"Weekly Maps Report – {week_label()}"
    msg["From"]    = os.environ["EMAIL_FROM"]
    msg["To"]      = os.environ["EMAIL_TO"]

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(os.environ["EMAIL_FROM"], os.environ["EMAIL_PASS"])
        s.send_message(msg)
    print("Summary email sent.")

def run_once():
    print(f"Starting scrape – {datetime.utcnow().isoformat()}")
    sheet   = get_sheet()
    summary = {}

    for sector, query in SECTORS.items():
        print(f"  Scraping: {sector}...")
        try:
            ws       = sheet.worksheet(sector)
        except gspread.exceptions.WorksheetNotFound:
            ws       = sheet.add_worksheet(title=sector, rows=1000, cols=20)

        raw      = scrape_sector(query)
        existing = get_existing_ids(ws)
        new_rows = deduplicate(existing, raw)
        valid, bad = [], []

        for row in new_rows:
            errs = validate(row)
            if errs:
                log_errors(sheet, sector, row, errs)
                bad.append(row)
            else:
                valid.append(row)

        append_rows(ws, valid)
        summary[sector] = {
            "new":    len(valid),
            "errors": len(bad),
            "total":  len(existing) + len(valid)
        }
        print(f"    Done – {len(valid)} new records, {len(bad)} errors")

    send_summary(summary)
    print("All done.")

if __name__ == "__main__":
    run_once()