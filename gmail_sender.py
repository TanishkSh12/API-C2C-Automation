import os
import smtplib
import time
import pandas as pd
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

RECRUITERS_CSV = "recruiters.csv"
HISTORY_CSV = "email_sent_history.csv"

# ⚠️ TEAM KA TEMPLATE YAHAN DAALO
SUBJECT_TEMPLATE = "Java Developer C2C Available — Immediate Joiner"

BODY_TEMPLATE = """Hi {name},

I noticed your post about Java Developer C2C role. I have a strong Java profile available immediately.

Skills: Java, Spring Boot, Microservices, PostgreSQL.

Would you be open to a quick call?

Best regards,
Your Name
Your Phone
"""

def send_emails():
    df = pd.read_csv(RECRUITERS_CSV)
    pending = df[df["email_sent_status"] == "pending"]

    if os.path.exists(HISTORY_CSV):
        history = pd.read_csv(HISTORY_CSV)
        already_sent = set(history["recruiter_email"].tolist())
    else:
        history = pd.DataFrame(columns=[
            "recruiter_name", "recruiter_email", "role", "post_url",
            "candidate", "email_sent_status", "timestamp", "subject",
            "message_id", "followup_count", "last_followup_at", "replied"
        ])
        already_sent = set()

    print("📧 SMTP connect kar rahe hain...")
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(os.getenv("GMAIL_EMAIL"), os.getenv("GMAIL_APP_PASSWORD"))
    print("✅ SMTP connected")

    for _, row in pending.iterrows():
        email = row["recruiter_email"]
        if email in already_sent:
            print(f"⏭️ Skip (already sent): {email}")
            continue

        msg = MIMEMultipart()
        msg["From"] = os.getenv("GMAIL_EMAIL")
        msg["To"] = email
        msg["Subject"] = SUBJECT_TEMPLATE
        body = BODY_TEMPLATE.format(name=row["recruiter_name"])
        msg.attach(MIMEText(body, "plain"))

        try:
            server.send_message(msg)
            status = "sent"
            print(f"✅ Sent → {email}")
        except Exception as e:
            status = "failed"
            print(f"❌ Failed → {email}: {e}")

        history.loc[len(history)] = {
            "recruiter_name": row["recruiter_name"],
            "recruiter_email": email,
            "role": "Java Developer",
            "post_url": row.get("post_url", ""),
            "candidate": "Your Name",
            "email_sent_status": status,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "subject": SUBJECT_TEMPLATE,
            "message_id": "",
            "followup_count": 0,
            "last_followup_at": "",
            "replied": 0,
        }
        history.to_csv(HISTORY_CSV, index=False)

        time.sleep(3)  # anti-throttle

    server.quit()
    print("✅ Done. Emails bhej diye.")

if __name__ == "__main__":
    send_emails()