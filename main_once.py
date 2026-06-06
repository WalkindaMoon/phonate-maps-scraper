import os
import time
import logging
from datetime import datetime

import gspread
from gspread.exceptions import APIError, SpreadsheetNotFound
from google.oauth2.service_account import Credentials

# =========================
# CONFIG
# =========================
SPREADSHEET_ID = "1IC8gC-P_hqghWhtvwIc1Wf07rhdoB1vH95VWf2J9ypU"
WORKSHEET_NAME = "Sheet1"  # change if needed
RETRY_COUNT = 3
RETRY_DELAY = 5  # seconds

# =========================
# LOGGING SETUP
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# =========================
# AUTH + CLIENT
# =========================
def get_client():
    """Create gspread client using service account credentials."""
    try:
        creds = Credentials.from_service_account_file(
            "service_account.json",
            scopes=["https://www.googleapis.com/auth/spreadsheets"]
        )
        client = gspread.authorize(creds)
        logging.info("✅ Google Sheets client initialized")
        return client
    except Exception as e:
        logging.error(f"❌ Failed to authenticate: {e}")
        raise


# =========================
# GET SHEET WITH RETRIES
# =========================
def get_sheet():
    """Open spreadsheet and worksheet with retry logic."""
    client = get_client()

    for attempt in range(1, RETRY_COUNT + 1):
        try:
            logging.info(f"Opening spreadsheet (Attempt {attempt})")
            spreadsheet = client.open_by_key(SPREADSHEET_ID)

            worksheet = spreadsheet.worksheet(WORKSHEET_NAME)
            logging.info(f"✅ Connected to worksheet: {WORKSHEET_NAME}")
            return worksheet

        except SpreadsheetNotFound:
            logging.error("❌ Spreadsheet not found.")
            logging.error("Check:")
            logging.error("- Spreadsheet ID is correct")
            logging.error("- Service account has access")
            raise

        except APIError as e:
            logging.warning(f"⚠️ API error: {e}")
            if attempt == RETRY_COUNT:
                raise
            time.sleep(RETRY_DELAY)

        except Exception as e:
            logging.error(f"❌ Unexpected error: {e}")
            if attempt == RETRY_COUNT:
                raise
            time.sleep(RETRY_DELAY)


# =========================
# MAIN TASK
# =========================
def run_once():
    logging.info(f"🚀 Starting scrape – {datetime.utcnow().isoformat()}")

    sheet = get_sheet()

    try:
        # Example: read current data
        data = sheet.get_all_values()
        logging.info(f"📊 Loaded {len(data)} rows")

        # Example: append new row
        new_row = ["Test", datetime.utcnow().isoformat()]
        sheet.append_row(new_row)

        logging.info("✅ Row appended successfully")

    except APIError as e:
        logging.error(f"❌ Failed during sheet operation: {e}")
        raise

    except Exception as e:
        logging.error(f"❌ Unexpected runtime error: {e}")
        raise

    logging.info("✅ Finished successfully")


# =========================
# ENTRY POINT
# =========================
if __name__ == "__main__":
    run_once()