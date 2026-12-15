# Order Status Tool-Calling Demo

A minimal Python script showing how an LLM (Gemini) uses **tool calling** (function calling).

## What is a tool call?
An LLM can't look up your data itself. With tool calling, you describe a function to the model.
When a user's question needs it, the model replies with the function name and arguments it wants
to use instead of a normal answer. Your code runs the function and sends the result back,
and the model turns it into a natural-language reply.

## Flow
1. User asks: "What's the status of order A123?"
2. Model returns a tool call: lookup_order_status(order_id="A123")
3. Script runs the function against a fake orders dictionary
4. Result is sent back to the model
5. Model writes the final answer

## Run it
1. Get a free API key at https://aistudio.google.com
2. `pip install google-genai python-dotenv`
3. Create `.env` with `GEMINI_API_KEY=your_key`
4. `python main.py`
