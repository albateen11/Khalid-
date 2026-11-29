# Learn to build with the Claude API

Three short, runnable lessons. Each file is heavily commented and ends with **TRY IT** exercises.

| # | File | You learn |
|---|---|---|
| 1 | `01_first_call.py` | Client, request parts, content blocks, `stop_reason`, token cost |
| 2 | `02_chatbot.py` | Conversation memory (the API is stateless) and streaming |
| 3 | `03_tools.py` | Tool use and the agent loop: how Claude acts in the world |

## Setup (once)

1. Get an API key at <https://platform.claude.com> (Settings, then API keys).
2. Install and set the key:

```bash
pip install anthropic
export ANTHROPIC_API_KEY="sk-ant-..."   # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."
```

3. Run a lesson from the repo root:

```bash
python learn/01_first_call.py
```

## The mental model

```
your code ──request──▶ Claude API ──response──▶ your code
   │  model, system, messages, tools          content blocks + stop_reason + usage
   │
   └─ if stop_reason == "tool_use": run the tool, send the result back, repeat
```

## Key terms

- **Model**: these lessons use `claude-opus-5-5`. `claude-sonnet-5-5` is cheaper; `claude-haiku-5-5` is cheapest and fastest.
- **Tokens**: billing units, about ¾ of a word. You pay for input and output tokens.
- **System prompt**: standing instructions for Claude's role and style.
- **Effort**: `output_config={"effort": "low" | "medium" | "high" | "xhigh" | "max"}` sets how hard Claude thinks.
- **Stop reason**: why the reply ended: `end_turn`, `tool_use`, `max_tokens` or `refusal`.
- **Fallbacks**: `fallbacks="default"` reruns a declined request on a suitable fallback model.

## Where to go next

- Read `hammor/advisors.py`: your research team is a real multi-agent app built on these ideas.
- Docs: <https://platform.claude.com/docs>
