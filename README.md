# AI Agent Course

Build AI agents in Python with Claude, from scratch. No framework: the loop is written by hand, so you can see every
step. Each episode is one project in its own folder, and the project grows as the course goes on.

Watch the course on YouTube: [the playlist](https://www.youtube.com/playlist?list=PLR54VSvrZO50) on
[my channel](https://www.youtube.com/@SilverFoxA).

| Episode | Folder | What you build |
| --- | --- | --- |
| 1. Build your first AI agent in Python | [`inbox-agent/`](inbox-agent) | An agent that works through an inbox: reads emails, drafts replies, adds tasks, asks before it sends, and remembers what you tell it |

## Episode 1: inbox-agent

Three files, about 170 lines in all:

- `hello.py`: one call to Claude, no tools. It can answer, but it can't see your inbox.
- `tools.py`: six tools as plain Python functions (`list_emails`, `read_email`, `save_draft`, `send_email`,
  `add_task`, `remember`), a schema that describes each one to Claude, and `run_tool`, which turns any error into a
  message Claude can act on.
- `agent.py`: the instructions (system prompt), the loop (call Claude, run the tools it asks for, send the results
  back, repeat, at most 20 steps) and a chat prompt.

`inbox/` holds five sample emails as text files, so you can run it without connecting a real mailbox.

### Run it

You need Python 3.10 or newer and an API key from the [Claude Console](https://console.anthropic.com).

```bash
cd inbox-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key-here
python agent.py
```

Then type `Go through my inbox.` and watch the tool calls. Things to try next:

- `Send the reply to Tom.` The agent asks you before anything is sent (`y` or `n`).
- `I don't take calls on Fridays. Remember that.` Quit, delete `drafts/`, run it again, and see the new drafts.
- `Read email 09.` There is no email 09: see how a tool error goes back to Claude as words, not a crash.

Type `quit` to stop. What the agent writes stays in the folder: `drafts/`, `outbox/` (sending writes a file here
instead of emailing anyone), `tasks.md` and `memory.md`. Delete them to start fresh.

Each run calls the Claude API, which costs a little. The model is set in `agent.py` and `hello.py`.

## Built by Madgeek

This course is made by [Madgeek](https://madgeek.ai). If you'd rather have an agent like this built for your
business, that's what we do.
