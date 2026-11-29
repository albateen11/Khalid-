"""Lesson 2: a chatbot with memory and streaming.

Run:  python learn/02_chatbot.py      (type 'quit' to exit)

What you'll learn
- The API is STATELESS: Claude remembers nothing between calls.
  "Memory" means you send the whole conversation every time.
- Streaming: print words as they are generated instead of waiting for the full answer.
"""
import anthropic

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

SYSTEM = "You are a helpful study buddy. Keep answers short and ask a follow-up question."

# This list IS the memory. Each turn we append the user's message and Claude's reply.
history = []

print("Chat with Claude. Type 'quit' to stop.\n")
while True:
    user_text = input("You: ").strip()
    if user_text.lower() in {"quit", "exit"}:
        break
    if not user_text:
        continue

    history.append({"role": "user", "content": user_text})

    print("Claude: ", end="", flush=True)
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=64000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM,
        messages=history,
    ) as stream:
        for text in stream.text_stream:  # pieces of text as they arrive
            print(text, end="", flush=True)
        response = stream.get_final_message()
    print("\n")

    if response.stop_reason == "refusal":
        print("(Claude declined that one.)\n")
        history.pop()  # forget the declined question
        continue

    # Append the FULL content (not just the text) so nothing is lost between turns.
    history.append({"role": "assistant", "content": response.content})

    print(f"[messages in memory: {len(history)}  input tokens this turn: {response.usage.input_tokens}]\n")

# TRY IT
# a) Tell it your name, then ask "What's my name?" It knows, because history is resent.
# b) Watch "input tokens" grow each turn. Long chats cost more, which is why
#    prompt caching (cache_control) and compaction exist.
# c) Comment out the line that appends Claude's reply. What breaks?
