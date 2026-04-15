from fastapi import APIRouter, Depends

from ..agents.service import IntentAgent, OrderAgent, StylistAgent, persist_agent_run
from ..db import get_db

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
def chat(payload, db=Depends(get_db)):
    user_id = payload.get("user_id", "demo-user")
    message = payload.get("message", "")
    intent = IntentAgent.detect_intent(message)

    if intent == "styling":
        reply = StylistAgent.respond(message)
        agent_name = "StylistAgent"
    elif intent == "search":
        names = ", ".join(p["name"] for p in db.data["products"][:3]) or "No products available"
        reply = f"Top picks: {names}"
        agent_name = "IntentAgent"
    elif intent == "add_to_cart":
        product = db.data["products"][0] if db.data["products"] else None
        if product:
            db.data["cart_items"].append({"id": db._next_id("cart_items"), "user_id": user_id, "product_id": product["id"], "quantity": 1})
            db.save()
            reply = f"Added {product['name']} to your cart."
        else:
            reply = "No products available to add."
        agent_name = "OrderAgent"
    elif intent == "checkout":
        reply = OrderAgent.checkout(db, user_id)
        agent_name = "OrderAgent"
    else:
        reply = "I can help with styling, product search, add-to-cart, and checkout."
        agent_name = "IntentAgent"

    persist_agent_run(db, user_id, agent_name, message, reply, intent)
    return {"reply": reply, "action": intent}
