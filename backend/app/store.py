import json
from pathlib import Path
from threading import Lock
from typing import Any

DATA_FILE = Path(__file__).resolve().parent.parent / "data.json"


class Store:
    def __init__(self):
        self._lock = Lock()
        self.data = {
            "products": [],
            "cart_items": [],
            "orders": [],
            "agent_runs": [],
            "artifacts": [],
            "agent_traces": [],
            "seq": {"products": 1, "cart_items": 1, "orders": 1, "agent_runs": 1, "artifacts": 1, "agent_traces": 1},
        }
        self.load()
        if not self.data["products"]:
            self.add_product({"name": "Classic White Tee", "description": "Soft cotton t-shirt", "price": 19.99, "category": "tops", "image_url": ""})
            self.add_product({"name": "Denim Jacket", "description": "Relaxed fit denim", "price": 79.0, "category": "outerwear", "image_url": ""})
            self.add_product({"name": "Black Sneakers", "description": "Comfort everyday shoes", "price": 69.5, "category": "footwear", "image_url": ""})

    def load(self):
        if DATA_FILE.exists():
            self.data = json.loads(DATA_FILE.read_text())

    def save(self):
        DATA_FILE.write_text(json.dumps(self.data, indent=2))

    def _next_id(self, key: str) -> int:
        value = self.data["seq"][key]
        self.data["seq"][key] += 1
        return value

    def list_products(self):
        return self.data["products"]

    def add_product(self, payload: dict[str, Any]):
        with self._lock:
            item = {"id": self._next_id("products"), **payload}
            self.data["products"].append(item)
            self.save()
            return item

    def get_product(self, product_id: int):
        return next((p for p in self.data["products"] if p["id"] == product_id), None)


store = Store()
