from fastapi import APIRouter, Depends, HTTPException

from ..db import get_db

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
def list_products(db=Depends(get_db)):
    return db.list_products()


@router.post("", status_code=201)
def create_product(payload, db=Depends(get_db)):
    for key in ["name", "price"]:
        if key not in payload:
            raise HTTPException(status_code=400, detail=f"Missing field: {key}")
    if float(payload.get("price", 0)) <= 0:
        raise HTTPException(status_code=400, detail="price must be > 0")

    product = db.add_product(
        {
            "name": payload["name"],
            "description": payload.get("description", ""),
            "price": float(payload["price"]),
            "category": payload.get("category", "general"),
            "image_url": payload.get("image_url", ""),
        }
    )
    return product


@router.get("/{product_id}")
def get_product(product_id: int, db=Depends(get_db)):
    product = db.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
