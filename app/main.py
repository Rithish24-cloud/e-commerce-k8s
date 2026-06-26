from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from typing import Dict, List
import os
import time
import uuid

app = FastAPI(
    title="E-commerce Kubernetes Hands-on API",
    description="Simple e-commerce API for Docker, Kubernetes, Jenkins and monitoring practice.",
    version="1.0.0",
)

REQUEST_COUNT = Counter(
    "ecommerce_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

REQUEST_LATENCY = Histogram(
    "ecommerce_http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
)


class CartItem(BaseModel):
    product_id: int = Field(..., example=1)
    quantity: int = Field(..., gt=0, example=2)


class OrderRequest(BaseModel):
    user_id: str = Field(..., example="rithish")


products = [
    {"id": 1, "name": "Laptop", "price": 55000, "stock": 10},
    {"id": 2, "name": "Mouse", "price": 600, "stock": 100},
    {"id": 3, "name": "Keyboard", "price": 1200, "stock": 50},
    {"id": 4, "name": "Headset", "price": 1800, "stock": 25},
]

carts: Dict[str, List[dict]] = {}
orders: List[dict] = []


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    latency = time.time() - start_time

    endpoint = request.url.path
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status_code=response.status_code,
    ).inc()

    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=endpoint,
    ).observe(latency)

    return response


@app.get("/")
def home():
    return {
        "message": "E-commerce API is running",
        "store_name": os.getenv("STORE_NAME", "Rithish Store"),
        "environment": os.getenv("APP_ENV", "local"),
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ecommerce-api",
        "environment": os.getenv("APP_ENV", "local"),
    }


@app.get("/products")
def get_products():
    return {"products": products}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="Product not found")


@app.post("/cart/{user_id}/items")
def add_to_cart(user_id: str, item: CartItem):
    product = next((p for p in products if p["id"] == item.product_id), None)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if item.quantity > product["stock"]:
        raise HTTPException(status_code=400, detail="Not enough stock")

    carts.setdefault(user_id, [])
    carts[user_id].append({
        "product_id": product["id"],
        "name": product["name"],
        "price": product["price"],
        "quantity": item.quantity,
        "total": product["price"] * item.quantity,
    })

    return {
        "message": "Item added to cart",
        "user_id": user_id,
        "cart": carts[user_id],
    }


@app.get("/cart/{user_id}")
def get_cart(user_id: str):
    cart = carts.get(user_id, [])
    total_amount = sum(item["total"] for item in cart)

    return {
        "user_id": user_id,
        "items": cart,
        "total_amount": total_amount,
    }


@app.post("/orders")
def create_order(order_request: OrderRequest):
    user_id = order_request.user_id
    cart = carts.get(user_id, [])

    if not cart:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order = {
        "order_id": str(uuid.uuid4()),
        "user_id": user_id,
        "items": cart,
        "total_amount": sum(item["total"] for item in cart),
        "status": "PLACED",
    }

    orders.append(order)
    carts[user_id] = []

    return {
        "message": "Order placed successfully",
        "order": order,
    }


@app.get("/orders")
def get_orders():
    return {"orders": orders}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
