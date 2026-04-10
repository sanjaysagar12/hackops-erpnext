import json
from datetime import datetime, timedelta
import time
import os

LOG_PATH = os.path.join(
    os.path.dirname(__file__),
    "frappe-bench",
    "sites",
    "mysite.local",
    "private",
    "logs",
    "procurement_email_logs.json"
)

def parse_delivery_date(item):
    # delivery_date is in YYYY-MM-DD
    try:
        return datetime.strptime(item["delivery_date"], "%Y-%m-%d")
    except Exception:
        return None

def callback_vendor(entry):
    print(f"[CALLBACK] Reminder to vendor '{entry['supplier']}' <{entry['email']}> for RFQ {entry['rfq_id']} (delivery: {entry['items'][0]['delivery_date']})")


def main():
    if not os.path.exists(LOG_PATH):
        print(f"Log file not found: {LOG_PATH}")
        return
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        try:
            logs = json.load(f)
        except Exception as e:
            print(f"Error reading log: {e}")
            return
    today = datetime.now().date()
    for entry in logs:
        status = entry.get("status", "").lower()
        items = entry.get("items", [])
        if not items:
            continue
        delivery_date = parse_delivery_date(items[0])
        if not delivery_date:
            continue
        days_until_delivery = (delivery_date.date() - today).days
        # 1 or 2 days before delivery: callback
        if status != "done" and days_until_delivery in [1, 2]:
            callback_vendor(entry)
        # After delivery date: callback once per day until status is done
        elif status != "done" and today > delivery_date.date():
            # To avoid spamming, you could log last callback date in a persistent store
            # For now, just print (simulate daily callback)
            callback_vendor(entry)

if __name__ == "__main__":
    print(LOG_PATH)
    main()