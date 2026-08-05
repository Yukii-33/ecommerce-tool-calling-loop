"""A small tool-calling loop for a solo shop's order desk."""

import json
import os
from collections.abc import Callable
from typing import Any

STOCK = {"canvas-tote": 7, "ceramic-mug": 3}
RESERVATIONS: dict[str, dict[str, Any]] = {}


def check_stock(sku: str) -> dict[str, Any]:
    """Return the quantity currently available for one SKU."""
    return {"sku": sku, "available": STOCK.get(sku, 0)}


def reserve_stock(sku: str, quantity: int, reservation_id: str) -> dict[str, Any]:
    """Reserve stock once; repeating the same reservation ID returns its first result."""
    if reservation_id in RESERVATIONS:
        return RESERVATIONS[reservation_id]

    available = STOCK.get(sku, 0)
    if quantity > available:
        result = {"reservation_id": reservation_id, "status": "unavailable", "available": available}
    else:
        STOCK[sku] = available - quantity
        result = {"reservation_id": reservation_id, "status": "reserved", "sku": sku, "quantity": quantity}
    RESERVATIONS[reservation_id] = result
    return result


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": "Check available units before promising an order.",
            "parameters": {
                "type": "object",
                "properties": {"sku": {"type": "string"}},
                "required": ["sku"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "reserve_stock",
            "description": "Reserve units after availability has been checked.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sku": {"type": "string"},
                    "quantity": {"type": "integer", "minimum": 1},
                    "reservation_id": {"type": "string"},
                },
                "required": ["sku", "quantity", "reservation_id"],
                "additionalProperties": False,
            },
        },
    },
]

HANDLERS: dict[str, Callable[..., dict[str, Any]]] = {
    "check_stock": check_stock,
    "reserve_stock": reserve_stock,
}


def run_order_request(customer_request: str) -> str:
    """Ask the model to use shop tools until it returns a customer-facing answer."""
    from openai import OpenAI

    ai = OpenAI(
        base_url="https://api.infrai.cc/v1",
        api_key=os.environ["INFRAI_API_KEY"],
        max_retries=3,
    )
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": "You run a small shop. Check stock before reserving it. Use each tool call ID as reservation_id when reserving. State the result briefly.",
        },
        {"role": "user", "content": customer_request},
    ]

    while True:
        completion = ai.chat.completions.create(
            model="auto",
            messages=messages,
            tools=TOOLS,
        )
        message = completion.choices[0].message
        messages.append(message.model_dump(exclude_none=True))

        if not message.tool_calls:
            return message.content or "Order request completed."

        for tool_call in message.tool_calls:
            handler = HANDLERS[tool_call.function.name]
            arguments = json.loads(tool_call.function.arguments)
            if tool_call.function.name == "reserve_stock":
                arguments["reservation_id"] = tool_call.id
            result = handler(**arguments)
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)}
            )


if __name__ == "__main__":
    print(run_order_request("Can I reserve two canvas-tote bags for order WEB-1042?"))
