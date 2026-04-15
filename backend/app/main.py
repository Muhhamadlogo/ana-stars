from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import analytics, cart, chat, health, orders, products

app = FastAPI(title="AI Telegram Mini App Store MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(chat.router)
app.include_router(analytics.router)
