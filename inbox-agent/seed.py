"""Copy the five sample emails in inbox/ into a test Gmail inbox, so you can
follow along without touching real mail. Nothing is sent to anyone.

    python seed.py you@gmail.com
"""
import base64
import pathlib
import sys
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid

from gmail import connect

HERE = pathlib.Path(__file__).parent
IST = timezone(timedelta(hours=5, minutes=30))

to = sys.argv[1]
mail = connect(scopes=["https://www.googleapis.com/auth/gmail.insert"],
               token="token-seed.json").users()

for n, f in enumerate(sorted((HERE / "inbox").glob("*.txt"))):
    head, body = f.read_text().split("\n\n", 1)
    fields = dict(line.split(": ", 1) for line in head.splitlines())
    day = datetime.strptime(f"{fields['Date']} 2026", "%a %d %b %Y")
    sent = day.replace(hour=9, minute=12 + n * 7, tzinfo=IST)

    msg = EmailMessage()
    msg["From"] = fields["From"]
    msg["To"] = to
    msg["Subject"] = fields["Subject"]
    msg["Date"] = format_datetime(sent)
    msg["Message-ID"] = make_msgid(domain=fields["From"].split("@")[1].rstrip(">"))
    msg.set_content(body)

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    mail.messages().insert(userId="me", internalDateSource="dateHeader",
                           body={"raw": raw, "labelIds": ["INBOX", "UNREAD"]}
                           ).execute(num_retries=3)
    print(f"Added {f.name}: {fields['Subject']}")
