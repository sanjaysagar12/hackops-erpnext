from imap_tools import MailBox
import base64
import os
import re
from dotenv import load_dotenv


def _load_env() -> None:
    repo_root = os.path.abspath(os.path.dirname(__file__))
    bench_env = os.path.join(repo_root, "frappe-bench", ".env")
    load_dotenv(bench_env)
    load_dotenv()


_load_env()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")
if not EMAIL or not APP_PASSWORD:
    raise RuntimeError("Missing EMAIL or APP_PASSWORD in .env")

def fetch_vendor_replies():
    replies = []


    import pathlib
    attachments_dir = os.path.join(os.path.dirname(__file__), "downloaded_attachments")
    os.makedirs(attachments_dir, exist_ok=True)

    with MailBox("imap.gmail.com").login(EMAIL, APP_PASSWORD) as mailbox:
        print("\n📥 Checking emails...\n")
        for msg in mailbox.fetch(limit=30, reverse=True):
            subject = msg.subject or ""
            body = msg.text if msg.text else msg.html
            from_email = ""
            from_name = ""
            from_values = getattr(msg, "from_values", None)
            if from_values:
                if isinstance(from_values, (list, tuple)):
                    first = from_values[0] if from_values else None
                else:
                    first = from_values
                if first:
                    from_email = getattr(first, "address", "") or ""
                    from_name = getattr(first, "name", "") or ""
            else:
                from_email = msg.from_ or ""

            print("📩 SUBJECT:", subject)

            # Improved filter (robust)
            if any(keyword in subject.lower() for keyword in ["rfq", "quote", "quotation"]):
                if body:
                    rfq_id = ""
                    match = re.search(r"RFQ-ID\s*[:#-]?\s*([A-Za-z0-9-]+)", subject, re.IGNORECASE)
                    if not match:
                        match = re.search(r"RFQ ID\s*[:#-]?\s*([A-Za-z0-9-]+)", body, re.IGNORECASE)
                    if match:
                        rfq_id = match.group(1).strip()

                    attachments = []
                    for attachment in getattr(msg, "attachments", []) or []:
                        content_type = getattr(attachment, "content_type", "") or ""
                        if content_type.lower().startswith("application/pdf"):
                            payload = getattr(attachment, "payload", b"") or b""
                            filename = getattr(attachment, "filename", "") or f"attachment_{rfq_id or 'unknown'}.pdf"
                            safe_filename = re.sub(r'[^\w\-.]', '_', filename)
                            file_path = os.path.join(attachments_dir, safe_filename)
                            # Save PDF to disk
                            with open(file_path, "wb") as f:
                                f.write(payload)
                            attachments.append(
                                {
                                    "filename": safe_filename,
                                    "file_path": file_path,
                                    "mime_type": content_type,
                                    "data_b64": base64.b64encode(payload).decode("ascii")
                                }
                            )

                    print("✅ MATCH FOUND\n")
                    replies.append(
                        {
                            "email": from_email.strip(),
                            "supplier": from_name.strip() or from_email.strip(),
                            "subject": subject,
                            "rfq_id": rfq_id,
                            "body": body.strip(),
                            "attachments": attachments,
                        }
                    )

        # Only keep the last 5 relevant replies
        replies = replies[:5]
    return replies