import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "What's in my inbox today?"}],
)

for block in response.content:
    if block.type == "text":
        print(block.text)
