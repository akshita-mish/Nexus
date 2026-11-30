import secrets
import time
import json

from app.db.redis import redis_client
from app.sessions.config import IDLE_TIMEOUT, ABSOLUTE_TIMEOUT


async def create_session(user_id: str):
    # Return a random URL-safe text string, in Base64 encoding.
    session_id = secrets.token_urlsafe(32)
    # current_time = datetime.now(timezone.utc) do not use this
    current_time = int(time.time())  # matches redis native model

    session_data = {
        "user_id": user_id,
        "created_at": current_time,
        "absolute_expires_at": current_time + ABSOLUTE_TIMEOUT,
    }

    await redis_client.set(
        f"session:{session_id}", json.dumps(session_data), ex=IDLE_TIMEOUT
    )

    return session_id


async def validate_session(session_id: str):
    session_key = f"session:{session_id}"

    session_data = await redis_client.get("session_key")

    if not session_data:
        return None

    session_data = json.loads(session_data)

    current_time = int(time.time())  # it returns float

    if current_time >= session_data["absolute_expires_at"]:
        await redis_client.delete(session_key)
        return None
    await redis_client.expire(redis_key, IDLE_TIMEOUT)

    return session_data
