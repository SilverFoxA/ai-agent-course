# AI Agent Course

Build AI agents in Python with Claude, from scratch. No framework: the loop is written by hand, so you can see every
step. The project grows as the course goes on, and each episode's version has a git tag: run `git checkout ep01`
to get the code exactly as it was at the end of episode 1.

Watch the course on YouTube: [the playlist](https://www.youtube.com/playlist?list=PLR54VSvrZO50) on
[my channel](https://www.youtube.com/@SilverFoxA).

| Episode | Folder | What you build |
| --- | --- | --- |
| 1. Build your first AI agent in Python | [`inbox-agent/`](inbox-agent) at tag [`ep01`](https://github.com/SilverFoxA/ai-agent-course/tree/ep01) | An agent that works through an inbox: reads emails, drafts replies, adds tasks, asks before it sends, and remembers what you tell it |
| 2. Connect your agent to a real inbox (Gmail API) | [`inbox-agent/`](inbox-agent) at tag [`ep02`](https://github.com/SilverFoxA/ai-agent-course/tree/ep02) | The same agent on a real Gmail inbox: searches and pages through mail, reads emails as plain text, saves replies as Gmail drafts in the same conversation, and reports Gmail's errors to Claude |

## Episode 1: inbox-agent

The code for this episode is at tag `ep01` (`git checkout ep01`). Three files, about 170 lines in all:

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

## Episode 2: a real Gmail inbox

The code for this episode is at tag `ep02`, and on `main` until the next episode. What changed:

- `gmail.py` (new): `connect()` signs you in to Google in the browser once, saves `token.json` and reuses it. It
  asks for two scopes only: read your mail (`gmail.readonly`) and write drafts (`gmail.compose`).
- `tools.py`: `list_emails` takes a Gmail search (`in:inbox`, `from:priya newer_than:7d`) and returns 10 emails at
  a time with a page token for the next 10. `read_email` returns plain text with quoted replies cut, 4,000
  characters at most. `save_draft` replies inside the email's conversation, and saving again updates that draft
  instead of making a second one. Every schema is `strict`, and a Gmail error goes back to Claude marked as an
  error, in words. `send_email` still writes to `outbox/` instead of emailing anyone.
- `agent.py`: the tool result carries `is_error`. Nothing else changes.
- `seed.py` (new): copies the five sample emails from `inbox/` into a test Gmail inbox. It inserts them directly,
  so nobody is emailed.

### Set up Google (about five minutes, no cost)

Use a Gmail account made for testing, not your real inbox. In the [Google Cloud console](https://console.cloud.google.com):

1. Create a project, then find the Gmail API in the API library and turn it on.
2. Open the Google Auth Platform (the sign-in screen). Give the app a name and a support email, set the audience to
   External and leave it in Testing. Add your test Gmail address as a test user.
3. Create an OAuth client of type Desktop app. Download its JSON file, rename it to `credentials.json` and put it in
   `inbox-agent/`.

`credentials.json` and the `token*.json` files are secrets, and this repo's `.gitignore` keeps them out of git. Keep
it that way in your own copy.

### Run it

```bash
cd inbox-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py you@gmail.com       # your test address: adds the five sample emails, once
export ANTHROPIC_API_KEY=your-key-here
python agent.py
```

The first run of each script opens your browser to sign in. Google warns that it hasn't verified the app: that's
expected for your own app in Testing, so continue. While the app is in Testing, Google ends the sign-in after seven
days, and the next run asks you to sign in again.

Then type `Go through my inbox.` and watch it page, read and save drafts. Things to try next:

- Open Gmail and go to Drafts: each reply sits under the email it answers.
- Ask again: `Go through my inbox.` There are still three drafts, updated rather than doubled.
- `Read email 1a2bad0000000000 and tell me what it says.` Gmail answers 404, and the agent tells you it can't find
  the email instead of crashing.

## Built by Madgeek

This course is made by [Madgeek](https://madgeek.ai). If you'd rather have an agent like this built for your
business, that's what we do.
