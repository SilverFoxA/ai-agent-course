"""A small AI agent: Claude, some tools, and a loop."""
import anthropic
from tools import TOOLS, MEMORY, run_tool

client = anthropic.Anthropic()
MAX_STEPS = 20

memory = MEMORY.read_text() if MEMORY.exists() else "Nothing yet."
SYSTEM = f"""You are Abhijit's inbox assistant.
Use your tools to work through his inbox. For each email decide:
reply, add a task, or ignore it.

Rules:
- Save replies as drafts. Only send when Abhijit asks you to.
- Keep replies short and friendly. Sign off as Abhijit.
- When Abhijit tells you a preference, save it with remember.
- End with a short summary of what you did.

What you remember about Abhijit:
{memory}"""


def run(messages):
    for step in range(MAX_STEPS):
        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "text":
                print(f"\nClaude: {block.text}")

        if response.stop_reason != "tool_use":
            return   # Claude is done (or stopped)

        results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  -> {block.name} {block.input}")
                content, is_error = run_tool(block.name, block.input)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": content,
                    "is_error": is_error,
                })
        messages.append({"role": "user", "content": results})

    print("Stopped after too many steps.")


messages = []
while True:
    text = input("\nYou: ")
    if text in ("quit", "exit"):
        break
    messages.append({"role": "user", "content": text})
    run(messages)
