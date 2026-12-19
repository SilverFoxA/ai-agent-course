"""The agent's tools: plain Python functions, and a description of each one
that Claude reads to decide when to use it."""
import base64
import pathlib
import re
from email.message import EmailMessage

from googleapiclient.errors import HttpError

from gmail import connect

HERE = pathlib.Path(__file__).parent
OUTBOX = HERE / "outbox"
TASKS = HERE / "tasks.md"
MEMORY = HERE / "memory.md"

mail = connect().users()
PAGE_SIZE = 10      # emails per page
MAX_BODY = 4000     # characters of one email Claude gets


def headers(msg):
    return {h["name"].lower(): h["value"] for h in msg["payload"]["headers"]}


def list_emails(query, page):
    found = mail.messages().list(userId="me", q=query, maxResults=PAGE_SIZE,
                                 pageToken=page or None).execute(num_retries=3)
    rows = []
    for m in found.get("messages", []):
        msg = mail.messages().get(
            userId="me", id=m["id"], format="metadata",
            metadataHeaders=["From", "Subject", "Date"]).execute(num_retries=3)
        h = headers(msg)
        rows.append(f"{m['id']}: {h.get('from')} | {h.get('subject')} | "
                    f"{h.get('date')}")
    if not rows:
        return "No emails match."
    if "nextPageToken" in found:
        rows.append("More emails: call again with page "
                    f"{found['nextPageToken']}")
    return "\n".join(rows)


def plain_text(part):
    if part.get("mimeType") == "text/plain" and part["body"].get("data"):
        return base64.urlsafe_b64decode(part["body"]["data"]).decode(
            "utf-8", "replace")
    for p in part.get("parts", []):
        text = plain_text(p)
        if text:
            return text
    return ""


def read_email(email_id):
    msg = mail.messages().get(userId="me", id=email_id,
                              format="full").execute(num_retries=3)
    h = headers(msg)
    body = plain_text(msg["payload"]) or msg.get("snippet", "")
    body = re.split(r"\n\s*On .{0,200}wrote:", body)[0]   # cut quoted replies
    return (f"From: {h.get('from')}\nSubject: {h.get('subject')}\n"
            f"Date: {h.get('date')}\n\n{body[:MAX_BODY]}")


def draft_on_thread(thread_id):
    drafts = mail.drafts().list(userId="me").execute(num_retries=3)
    for d in drafts.get("drafts", []):
        if d["message"]["threadId"] == thread_id:
            return d["id"]


def save_draft(email_id, body):
    original = mail.messages().get(
        userId="me", id=email_id, format="metadata",
        metadataHeaders=["From", "Reply-To", "Subject", "Message-ID",
                         "References"]).execute(num_retries=3)
    h = headers(original)
    reply = EmailMessage()
    reply["To"] = h.get("reply-to") or h["from"]
    subject = h.get("subject", "")
    reply["Subject"] = subject if subject.lower().startswith("re:") \
        else f"Re: {subject}"
    if "message-id" in h:   # so mail apps show it in the same conversation
        reply["In-Reply-To"] = h["message-id"]
        refs = f"{h.get('references', '')} {h['message-id']}"
        reply["References"] = refs.strip()
    reply.set_content(body)
    raw = base64.urlsafe_b64encode(reply.as_bytes()).decode()
    draft = {"message": {"raw": raw, "threadId": original["threadId"]}}

    existing = draft_on_thread(original["threadId"])
    if existing:   # saving twice must not make two drafts
        mail.drafts().update(userId="me", id=existing,
                             body=draft).execute(num_retries=3)
        return "Updated the draft already on this thread"
    mail.drafts().create(userId="me", body=draft).execute(num_retries=3)
    return "Draft saved in Gmail"


def send_email(to, subject, body):
    print(f"\n   To: {to}\n   Subject: {subject}\n\n{body}\n")
    if input("   Send this email? (y/n) ").strip().lower() != "y":
        return "Abhijit said no. Do not send it."
    OUTBOX.mkdir(exist_ok=True)   # swap this for your email provider
    f = OUTBOX / f"{len(list(OUTBOX.glob('*.txt'))) + 1:02}.txt"
    f.write_text(f"To: {to}\nSubject: {subject}\n\n{body}\n")
    return "Sent"


def add_task(task, due):
    with TASKS.open("a") as f:
        f.write(f"- [ ] {task} (due {due})\n")
    return "Task added"


def remember(fact):
    with MEMORY.open("a") as f:
        f.write(f"- {fact}\n")
    return "Saved to memory"


def schema(name, description, **params):
    return {
        "name": name,
        "description": description,
        "strict": True,   # Claude's input always matches the schema
        "input_schema": {
            "type": "object",
            "properties": {p: {"type": "string", "description": d}
                           for p, d in params.items()},
            "required": list(params),
            "additionalProperties": False,
        },
    }


TOOLS = [
    schema("list_emails", "List emails in Gmail, newest first, 10 at a "
           "time: id, sender, subject, date.",
           query="A Gmail search, like in:inbox or from:priya newer_than:7d",
           page="Empty for the first page, or the page from the last call"),
    schema("read_email", "Read one email in full.",
           email_id="An id from list_emails"),
    schema("save_draft", "Save a reply to an email as a Gmail draft, in the "
           "same conversation. Saving again for the same email updates that "
           "draft. Nothing is sent.",
           email_id="The id of the email you are replying to",
           body="The reply"),
    schema("send_email", "Send an email. Abhijit approves it first. "
           "Only use when he asks you to send.",
           to="Email address", subject="Subject line", body="The email"),
    schema("add_task", "Add a task to Abhijit's to-do list.",
           task="What to do", due="When, like Friday"),
    schema("remember", "Save a lasting preference or fact about Abhijit "
           "so you know it next time.", fact="One short sentence"),
]

FUNCTIONS = {"list_emails": list_emails, "read_email": read_email,
             "save_draft": save_draft, "send_email": send_email,
             "add_task": add_task, "remember": remember}


def run_tool(name, args):
    """Returns the result and whether it is an error."""
    try:
        return FUNCTIONS[name](**args), False
    except HttpError as e:   # Gmail said no: tell Claude why, in words
        return f"Gmail error {e.status_code}: {e.reason}", True
    except Exception as e:
        return f"Error: {e}", True
