python
from apscheduler.schedulers.blocking import BlockingScheduler
from scraper import scrape_sector, SECTORS, get_sheet
from validator import validate, deduplicate
from sheets_writer import get_existing_ids, append_rows, log_errors
import smtplib, os
from email.mime.text import MIMEText
import json, os
from google.oauth2.service_account import Credentials

def get_sheet():
    creds_json = json.loads(os.environ["GOOGLE_CREDENTIALS"])
    creds = Credentials.from_service_account_info(creds_json, scopes=SCOPES)
    client = gspread.authorize(creds)
    #return client.open("Phonate_Maps_Data")
    return client.open_by_key("1IC8gC-P_hqghWhtvwIc1Wf07rhdoB1vH95VWf2J9ypU/edit?gid=641455236#gid=641455236")
def run_daily():
    sheet   = get_sheet()
    summary = {}
    for sector, query in SECTORS.items():
        ws          = sheet.worksheet(sector)
        raw         = scrape_sector(query)
        existing    = get_existing_ids(ws)
        new_rows    = deduplicate(existing, raw)
        valid, bad  = [], []
        for row in new_rows:
            errs = validate(row)
            if errs:
                log_errors(sheet, sector, row, errs)
                bad.append(row)
            else:
                valid.append(row)
        append_rows(ws, valid)
        summary[sector] = {"new": len(valid), "errors": len(bad), "total": len(existing) + len(valid)}
    send_summary(summary)
def send_summary(summary):
    body = "📊 Weekly Maps Scrape Summary\n\n"
    for sector, s in summary.items():
        body += f"  {sector}: +{s['new']} new | {s['errors']} errors | {s['total']} total\n"
    msg            = MIMEText(body)
    msg["Subject"] = f"Weekly Maps Scrape Report – w/c {datetime.utcnow().date()}"
    msg["From"]    = os.environ["EMAIL_FROM"]
    msg["To"]      = os.environ["EMAIL_TO"]
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(os.environ["EMAIL_FROM"], os.environ["EMAIL_PASS"])
        s.send_message(msg)
scheduler = BlockingScheduler()
scheduler.add_job(run_daily, "cron", day_of_week="mon", hour=7, minute=0) # runs weekly on Monday at 07:00 UTC
scheduler.start()
