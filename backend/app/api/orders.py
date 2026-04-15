from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from ..db import get_db

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", status_code=201)
def create_order(payload, db=Depends(get_db)):
    user_id = payload.get("user_id")
    cart_items = [i for i in db.data["cart_items"] if i["user_id"] == user_id]
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0
    for item in cart_items:
        product = db.get_product(item["product_id"])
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
    return order
