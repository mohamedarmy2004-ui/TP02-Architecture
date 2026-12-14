
import hashlib
import json
import os

import redis
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Mission Control API")

# Redis connection
cache = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    socket_connect_timeout=1,
    socket_timeout=1,
    decode_responses=True
)


# Ticket validation
class Ticket(BaseModel):
    description: str = Field(min_length=3, max_length=500)


# Classification rules
def classify(text):
    text = text.lower()

    if any(w in text for w in ("server", "serveur", "down")):
        return {
            "category": "infrastructure",
            "priority": "high"
        }

    if any(w in text for w in ("wifi", "network", "reseau")):
        return {
            "category": "network",
            "priority": "high"
        }

    if any(w in text for w in ("login", "password")):
        return {
            "category": "authentication",
            "priority": "medium"
        }

    return {
        "category": "unknown",
        "priority": "low"
    }


# Health check
@app.get("/health")
def health():
    return {"status": "ok"}


# Classification endpoint
@app.post("/classify")
def predict(ticket: Ticket):

    text = ticket.description.strip().lower()

    key = "v1:" + hashlib.sha256(
        text.encode()
    ).hexdigest()

    # Try Redis cache
    try:
        value = cache.get(key)

        if value:
            return {
                **json.loads(value),
                "cache": "hit"
            }

    except redis.RedisError:
        pass

    # Classify incident
    result = classify(text)

    # Save result in Redis
    try:
        cache.setex(key, 120, json.dumps(result))

    except redis.RedisError:
        return {
            **result,
            "cache": "unavailable"
        }

    return {
        **result,
        "cache": "miss"
    }
