import json
import os
import smtplib
import logging
import time
from datetime import datetime, date
from email.mime.text import MIMEText

import gspread
from google.oauth2.service_account import Credentials
from gspread.exceptions import APIError

from scraper import scrape_sector, SECTORS
from validator import validate, deduplicate
from sheets_writer import get_existing_ids, append_rows, log_errors, get_tab_name

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger(__name__)

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

# ✅ ---------------- GOOGLE CONNECTION ----------------
def get_client():
    raw = os.environ.get("GOOGLE_CREDENTIALS", "")
    if not raw:
        raise ValueError("GOOGLE_CREDENTIALS secret is not set")

    creds = Credentials.from_service_account_info(json.loads(raw), scopes=SCOPES)
    return gspread.authorize(creds)


def get_sheet():
    client = get_client()
    return client.open_by_key("1IC8gC-P_hqghWhtvwIc1Wf07rhdoB1vH95VWf2J9ypU")


# ✅ ---------------- UTIL ----------------
def week_label():
    today = date.today()
    return f"{today.isocalendar().year}-W{today.isocalendar().week:02d}"


def send_summary(summary):
    email_from = os.environ.get("EMAIL_FROM", "")
    email_to   = os.environ.get("EMAIL_TO", "")
    email_pass = os.environ.get("EMAIL_PASS", "")

    if not all([email_from, email_to, email_pass]):
        log.warning("Email secrets not set - skipping summary email")
        return

    body = "Daily Maps Scrape Summary\n\n"
    for sector, s in summary.items():
        body += f"{sector}: +{s['new']} new | {s['errors']} errors | {s['total']} total\n"

    body += f"\nWeek:   {week_label()}"
    body += f"\nRan at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"

    msg = MIMEText(body)
    msg["Subject"] = f"Daily Maps Report - {week_label()}"
    msg["From"]    = email_from
    msg["To"]      = email_to

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(email_from, email_pass)
            s.send_message(msg)
        log.info("Summary email sent")
    except Exception as e:
        log.error(f"Email failed: {e}")


# ✅ ---------------- SAFE WORKSHEET HANDLING ----------------
def get_or_create_worksheet(sheet, cache, tab_name):
    for attempt in range(3):
        try:
            ws = cache.get(tab_name)
            if ws:
                return ws

            log.info(f"Creating tab: {tab_name}")
            ws = sheet.add_worksheet(title=tab_name, rows=1000, cols=20)
            cache[tab_name] = ws
            return ws

        except APIError as e:
            if "429" in str(e):
                log.warning("Rate limit hit, retrying in 5 seconds...")
                time.sleep(5)
            else:
                raise


# ✅ ---------------- MAIN LOGIC ----------------
def run_once():
    log.info(f"Starting scrape - {datetime.utcnow().isoformat()}")

    try:
        sheet = get_sheet()
        log.info("Connected to Google Sheet")

        # ✅ IMPORTANT: Cache all worksheets (prevents 429 errors)
        all_worksheets = {ws.title: ws for ws in sheet.worksheets()}

    except Exception as e:
        log.error(f"Failed to connect to sheet: {e}")
        raise

    summary = {}

    for sector, query in SECTORS.items():
        tab_name = get_tab_name(sector)
        log.info(f"Scraping: {sector}")

        # ✅ Prevent hitting API burst limits
        time.sleep(1)

        try:
            ws = get_or_create_worksheet(sheet, all_worksheets, tab_name)

            raw      = scrape_sector(query)
            existing = get_existing_ids(ws)
            new_rows = deduplicate(existing, raw)

            valid, bad = [], []

            for row in new_rows:
                errs = validate(row)
                if errs:
                    log_errors(sheet, tab_name, row, errs)
                    bad.append(row)
                else:
                    valid.append(row)

            append_rows(ws, valid)

            summary[sector] = {
                "new": len(valid),
                "errors": len(bad),
                "total": len(existing) + len(valid),
            }

            log.info(f"Done {sector}: {len(valid)} new, {len(bad)} errors")

        except Exception as e:
            log.error(f"{sector} failed: {e}")
            summary[sector] = {"new": 0, "errors": 1, "total": 0}

    send_summary(summary)
    log.info("All done.")


# ✅ ---------------- ENTRY ----------------
if __name__ == "__main__":
    run_once()
``