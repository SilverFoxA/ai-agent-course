"""The agent's tools: plain Python functions, and a description of each one
that Claude reads to decide when to use it."""
import pathlib

HERE = pathlib.Path(__file__).parent
INBOX = HERE / "inbox"
DRAFTS = HERE / "drafts"
OUTBOX = HERE / "outbox"
TASKS = HERE / "tasks.md"
MEMORY = HERE / "memory.md"


def list_emails():
    rows = []
    for f in sorted(INBOX.glob("*.txt")):
        lines = f.read_text().splitlines()
        rows.append(f"{f.stem}: {lines[0][6:]} | {lines[1][9:]}")
    return "\n".join(rows)


def read_email(email_id):
    f = INBOX / f"{email_id}.txt"
    if not f.exists():
        return f"No email with id {email_id}"
    return f.read_text()


def save_draft(to, subject, body):
    DRAFTS.mkdir(exist_ok=True)
    f = DRAFTS / f"{len(list(DRAFTS.glob('*.txt'))) + 1:02}.txt"
    f.write_text(f"To: {to}\nSubject: {subject}\n\n{body}\n")
    return f"Draft saved as {f.name}"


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
        "input_schema": {
            "type": "object",
            "properties": {p: {"type": "string", "description": d}
                           for p, d in params.items()},
            "required": list(params),
        },
    }


TOOLS = [
    schema("list_emails", "List every email in the inbox: id, sender, "
           "subject."),
    schema("read_email", "Read one email in full.",
           email_id="The id from list_emails, like 01"),
    schema("save_draft", "Save a reply as a draft. Nothing is sent.",
           to="Email address", subject="Subject line", body="The reply"),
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
    try:
        return FUNCTIONS[name](**args)
    except Exception as e:   # tell Claude what went wrong; it can retry
        return f"Error: {e}"
