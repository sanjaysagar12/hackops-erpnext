# Procurement RFQ Workflow (Frappe/ERPNext)

This repo contains a Frappe/ERPNext bench with a custom Procurement RFQ workflow:
- Quick list selection for Items and Vendors
- Gemini-generated RFQ drafts
- Email sending via Gmail SMTP
- Email log with scoring based on vendor replies (including PDF attachments)

## Prerequisites
- Python 3.10+ (3.12 OK)
- Node.js 16+ (for Frappe frontend assets)
- A running Frappe/ERPNext bench
- Gmail account with App Password enabled
- Gemini API key

## Environment Variables
Create a `.env` file in `frappe-bench/`:

```
GEMINI_API_KEY=YOUR_GEMINI_KEY
EMAIL=your_email@gmail.com
APP_PASSWORD=your_app_password
```

## Install / Setup
1) Ensure Frappe/ERPNext apps are installed in `frappe-bench/apps`.
2) Start the bench:
   - `bench start`
3) Open the site in the browser and use the Procurement workspace.

## Workflow
1) Select Items and Vendors from the Quick List.
2) Click Continue and fill Procurement Details.
3) Review the summary and generate drafts.
4) Send emails to vendors.
5) Email Logs are shown below the Vendor Quick List.

## Vendor Replies + Scoring (Gemini + PDF)
The script reads vendor replies every 10 minutes, extracts PDFs, and calls Gemini for scoring.

Run manually:
```
python3 procurement_reply_job.py
```

### Schedule (every 10 minutes)
Linux/WSL cron example:
```
*/10 * * * * cd /mnt/c/Workspace/hackathon/origin/erpnext && /usr/bin/python3 procurement_reply_job.py >> /tmp/procurement_reply_job.log 2>&1
```

## Logs
Email logs are stored at:
```
frappe-bench/sites/<site>/private/logs/procurement_email_logs.json
```

## Notes
- Gmail IMAP must be enabled for reading replies.
- The script matches replies by `RFQ-ID` first, then sender email.
- Do not commit `.env` or `frappe-bench/sites` to git.
