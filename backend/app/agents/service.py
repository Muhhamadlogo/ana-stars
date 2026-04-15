from datetime import datetime


class IntentAgent:
    @staticmethod
    def detect_intent(message: str) -> str:
        text = message.lower()
        if any(k in text for k in ["style", "outfit", "look"]):
            return "styling"
        if any(k in text for k in ["find", "search", "product", "catalog"]):
            return "search"
        if any(k in text for k in ["add", "cart"]):
            return "add_to_cart"
        if any(k in text for k in ["checkout", "order", "buy"]):
            return "checkout"
        return "generic"


class StylistAgent:
    @staticmethod
    def respond(message: str) -> str:
        return f"Style tip: pair neutral basics with one statement item. ({message[:60]})"


class OrderAgent:
    @staticmethod
    def checkout(db, user_id: str) -> str:
        cart_items = [i for i in db.data["cart_items"] if i["user_id"] == user_id]
        if not cart_items:
            return "Your cart is empty. Add items before checkout."

        total = 0
        for item in cart_items:
            product = next((p for p in db.data["products"] if p["id"] == item["product_id"]), None)
            if product:
                total += item["quantity"] * product["price"]

        order = {
            "id": db._next_id("orders"),
            "user_id": user_id,
            "total": round(total, 2),
            "status": "created",
            "created_at": datetime.utcnow().isoformat(),
        }
        db.data["orders"].append(order)
        db.data["cart_items"] = [i for i in db.data["cart_items"] if i["user_id"] != user_id]
        db.save()
        return f"Checkout complete. Order #{order['id']} created for ${total:.2f}."


def persist_agent_run(db, user_id: str, agent_name: str, message: str, reply: str, intent: str):
    run = {
        "id": db._next_id("agent_runs"),
        "user_id": user_id,
        "agent_name": agent_name,
        "input_text": message,
        "output_text": reply,
        "created_at": datetime.utcnow().isoformat(),
    }
    db.data["agent_runs"].append(run)
    db.data["artifacts"].append({"id": db._next_id("artifacts"), "run_id": run["id"], "key": "intent", "value": intent})
    db.data["agent_traces"].append({"id": db._next_id("agent_traces"), "run_id": run["id"], "step": "intent_detection", "detail": f"intent={intent}"})
    db.data["agent_traces"].append({"id": db._next_id("agent_traces"), "run_id": run["id"], "step": "response_generation", "detail": reply[:500]})
    db.save()
