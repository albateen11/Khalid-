"""Lesson 1: your first call to Claude.

Run:  python learn/01_first_call.py

What you'll learn
- How to create a client (it reads ANTHROPIC_API_KEY from your environment)
- What a request contains: model, max_tokens, system, messages
- What comes back: content blocks, stop_reason, and token usage (which is what you pay for)
"""
import anthropic

MODEL = "claude-opus-5-5"

# 1. The client. Never paste your key into code; set ANTHROPIC_API_KEY instead.
client = anthropic.Anthropic()

# 2. The request.
#    - system:   the "job description" for Claude (tone, role, rules)
#    - messages: the conversation so far; it must start with a "user" message
#    - fallbacks="default": if Claude Opus 5.5's safety check declines a request, the API
#      retries on a suitable fallback model automatically (needs the beta header below)
response = client.beta.messages.create(
    model=MODEL,
    max_tokens=16000,
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",
    system="You are a friendly teacher. Explain things to a beginner in under 100 words.",
    messages=[
        {"role": "user", "content": "What is a stock dividend?"},
    ],
)

# 3. Always check WHY Claude stopped before reading the answer.
if response.stop_reason == "refusal":
    print("Claude declined this request.")
elif response.stop_reason == "max_tokens":
    print("The answer was cut off. Raise max_tokens.")

# 4. The answer is a list of "content blocks". Text blocks hold the reply.
#    (There may also be "thinking" blocks: Claude's private reasoning.)
for block in response.content:
    if block.type == "text":
        print(block.text)

# 5. Usage: tokens in and out. Opus 5.5 costs $4 per million input tokens
#    and $20 per million output tokens.
u = response.usage
cost = u.input_tokens * 4 / 1_000_000 + u.output_tokens * 20 / 1_000_000
print(f"\n[stop_reason={response.stop_reason}  in={u.input_tokens}  out={u.output_tokens}  ~${cost:.4f}]")

# TRY IT
# a) Change the system prompt to "Answer like a pirate." What changes?
# b) Ask the same question twice. Are the answers identical? (No: generation is not deterministic.)
# c) Add output_config={"effort": "low"} and compare speed and token counts with "high".
