import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---------- Setup ----------
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"   # if this errors, check AI Studio for the current Flash model name

# ---------- Fake data ----------
ORDERS = {
    "A123": {"status": "Shipped", "eta": "2026-12-18", "item": "Wireless Mouse"},
    "A124": {"status": "Processing", "eta": "2026-12-22", "item": "USB-C Hub"},
    "A125": {"status": "Delivered", "eta": "2026-12-10", "item": "Laptop Stand"},
    "B201": {"status": "Cancelled", "eta": None, "item": "Webcam"},
    "B202": {"status": "Out for delivery", "eta": "2026-12-15", "item": "Keyboard"},
    "C301": {"status": "Shipped", "eta": "2026-12-20", "item": "Monitor Arm"},
}

# ---------- The real tool ----------
def lookup_order_status(order_id: str) -> dict:
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"error": f"No order found with ID {order_id}"}
    return {"order_id": order_id.upper(), **order}

# ---------- Tool schema ----------
order_tool_declaration = {
    "name": "lookup_order_status",
    "description": "Look up the current status, item and estimated delivery date of a customer order by its order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The order ID, for example A123",
            }
        },
        "required": ["order_id"],
    },
}

tools = types.Tool(function_declarations=[order_tool_declaration])

config = types.GenerateContentConfig(
    tools=[tools],
    # Turn off the SDK's auto-calling so YOU handle the tool call manually
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

# ---------- Send the user message ----------
contents = [
    types.Content(role="user", parts=[types.Part(text="What's the status of order A123?")])
]

response = client.models.generate_content(model=MODEL, contents=contents, config=config)

print("RAW RESPONSE:")
print(response)

print("\nFUNCTION CALLS:")
print(response.function_calls)

# ---------- Glue code ----------
TOOL_REGISTRY = {"lookup_order_status": lookup_order_status}

if not response.function_calls:
    # Model answered directly without needing the tool
    print("\nFINAL ANSWER:", response.text)
else:
    call = response.function_calls[0]
    result = TOOL_REGISTRY[call.name](**call.args)
    print("\nTOOL RESULT:", result)

    # 1. Add the model's tool-call message to the history
    contents.append(response.candidates[0].content)

    # 2. Add your tool result
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_function_response(name=call.name, response={"result": result})],
        )
    )

    # 3. Ask the model again, now that it has the tool result
    final = client.models.generate_content(model=MODEL, contents=contents, config=config)
    print("\nFINAL ANSWER:", final.text)