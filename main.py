import json
from pathlib import Path
from google import genai

MODEL = "gemini-3.5-flash-lite"
PRODUCTS_FILE = Path(__file__).parent / "products.json"


# The real function. Only our code runs it, never the AI.
def get_price(product_name):
    products = json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"))
    price = products.get(product_name.strip().lower())
    if price is None:
        return {"error": f"Product '{product_name}' not found"}
    return {"product": product_name, "price_eur": price}


# The description of the function that the AI reads
price_tool = {
    "type": "function",
    "name": "get_price",
    "description": "Looks up the price of a product in euros.",
    "parameters": {
        "type": "object",
        "properties": {
            "product_name": {
                "type": "string",
                "description": "Singular product name, e.g. 'apple'",
            }
        },
        "required": ["product_name"],
    },
}

client = genai.Client()  # reads the GEMINI_API_KEY environment variable
next_input = input("Ask about a price: ")
previous_id = None

for _ in range(5):  # a limit, so it can't loop forever
    reply = client.interactions.create(
        model=MODEL,
        input=next_input,
        tools=[price_tool],
        previous_interaction_id=previous_id,
    )

    results = []
    for step in reply.steps:
        if step.type == "function_call":
            if step.name == "get_price":
                result = get_price(**step.arguments)
            else:
                result = {"error": "Unknown function"}
            print(f"[tool] {step.name}({step.arguments}) -> {result}")
            results.append({
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": [{"type": "text", "text": json.dumps(result)}],
            })

    if not results:  # no function requested, so this is the final answer
        print(reply.output_text)
        break

    next_input = results
    previous_id = reply.id
else:
    print("Stopped: too many tool calls.")