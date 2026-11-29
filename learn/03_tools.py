"""Lesson 3: tools, or how Claude becomes an agent.

Run:  python learn/03_tools.py

What you'll learn
- Claude can't run code or see live data by itself. You give it TOOLS:
  a name, a description, and a JSON schema for the inputs.
- Claude decides when to call a tool. YOUR code runs it and sends back the result.
- Repeating that until Claude is finished is the "agent loop".
"""
import json

import anthropic

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

# ---- 1. Real Python functions (fake data here, to keep the lesson offline-friendly)
PRICES = {"EMAAR": 9.85, "ADNOCDIST": 3.62, "FAB": 14.10}  # AED, made-up numbers


def get_stock_price(symbol: str) -> dict:
    symbol = symbol.upper()
    if symbol not in PRICES:
        return {"error": f"unknown symbol {symbol}", "known": sorted(PRICES)}
    return {"symbol": symbol, "price_aed": PRICES[symbol]}


def calculate(expression: str) -> dict:
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return {"error": "only numbers and + - * / ( ) are allowed"}
    return {"result": eval(expression)}  # safe here: the characters are checked above


FUNCTIONS = {"get_stock_price": get_stock_price, "calculate": calculate}

# ---- 2. Describe them to Claude. Good descriptions matter a lot.
TOOLS = [
    {
        "name": "get_stock_price",
        "description": "Get the latest price in AED for a UAE stock symbol, e.g. EMAAR.",
        "input_schema": {
            "type": "object",
            "properties": {"symbol": {"type": "string", "description": "Ticker symbol"}},
            "required": ["symbol"],
            "additionalProperties": False,
        },
        "strict": True,  # guarantees the inputs match the schema
    },
    {
        "name": "calculate",
        "description": "Evaluate an arithmetic expression. Use this for any maths.",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

# ---- 3. The agent loop
messages = [{
    "role": "user",
    "content": "I have 5,000 AED. How many whole EMAAR shares can I buy, and what is left over?",
}]

for step in range(10):  # safety limit so a loop can never run forever
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        tools=TOOLS,
        messages=messages,
    )
    # Keep Claude's whole turn, including its tool requests.
    messages.append({"role": "assistant", "content": response.content})

    if response.stop_reason != "tool_use":
        break  # Claude is done (or declined, or ran out of tokens)

    # Run every tool Claude asked for, then send ALL results back in ONE user message.
    results = []
    for block in response.content:
        if block.type == "tool_use":
            output = FUNCTIONS[block.name](**block.input)
            print(f"  [step {step + 1}] Claude called {block.name}({block.input}) -> {output}")
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(output),
                "is_error": "error" in output,
            })
    messages.append({"role": "user", "content": results})

if response.stop_reason == "refusal":
    print("Claude declined this request.")
else:
    print("\n" + "".join(b.text for b in response.content if b.type == "text"))

# TRY IT
# a) Ask about a symbol that doesn't exist ("ZZZ"). Watch Claude handle the error.
# b) Add a third tool, get_dividend_yield(symbol), and ask which stock pays the most.
# c) Remove the word "maths" from calculate's description. Does Claude still use it?
#
# Next step: open hammor/advisors.py. Your team of analysts uses the same ideas
# (system prompts, streaming, a web search tool, refusal fallbacks) at a larger scale.
