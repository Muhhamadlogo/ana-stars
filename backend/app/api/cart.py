from fastapi import APIRouter, Depends, HTTPException, Response

from ..db import get_db

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("/{user_id}")
def get_cart(user_id: str, db=Depends(get_db)):
    items = [i.copy() for i in db.data["cart_items"] if i["user_id"] == user_id]
    for item in items:
        item["product"] = db.get_product(item["product_id"])
    return items


@router.post("/items", status_code=201)
def add_cart_item(payload, db=Depends(get_db)):
    product = db.get_product(int(payload.get("product_id", 0)))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    quantity = int(payload.get("quantity", 1))
    if quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be >= 1")

    item = {
        "id": db._next_id("cart_items"),
        "user_id": payload["user_id"],
        "product_id": product["id"],
        "quantity": quantity,
        "product": product,
    }
    db.data["cart_items"].append({k: v for k, v in item.items() if k != "product"})
    db.save()
    return item


@router.patch("/items/{id}")
def patch_cart_item(id: int, payload, db=Depends(get_db)):
    item = next((i for i in db.data["cart_items"] if i["id"] == id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    quantity = int(payload.get("quantity", 1))
    if quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be >= 1")
    item["quantity"] = quantity
    db.save()
    return {**item, "product": db.get_product(item["product_id"])}


@router.delete("/items/{id}", status_code=204)
def delete_cart_item(id: int, db=Depends(get_db)):
    before = len(db.data["cart_items"])
    db.data["cart_items"] = [i for i in db.data["cart_items"] if i["id"] != id]
    if len(db.data["cart_items"]) == before:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.save()
    return Response(status_code=204)
