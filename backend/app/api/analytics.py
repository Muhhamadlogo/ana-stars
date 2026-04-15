from fastapi import APIRouter, Depends

from ..db import get_db

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def summary(db=Depends(get_db)):
    return {
        "products": len(db.data["products"]),
        "cart_items": len(db.data["cart_items"]),
        "orders": len(db.data["orders"]),
        "agent_runs": len(db.data["agent_runs"]),
    }
