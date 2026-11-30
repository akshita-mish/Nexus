from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.config import client, create_indexs
from app.db.redis import redis_client
from app.api.routes.health import router as health_router
from app.users.routes import router as auth_router
from app.workspaces.routes import router as workspace_router
from app.members.routes import router as members_router
from app.sessions.routes import router as session_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await client.admin.command("ping")
    await create_indexs()
    print("MongoDB connected successfully!")

    # redis connection
    await redis_client.ping()
    print("Redis Connected")

    yield

    await client.close()
    print("Mongodb connection close")

    await redis_client.aclose()
    print("Redis Connection Closed")


app = FastAPI(lifespan=lifespan)


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(workspace_router)
app.include_router(members_router)
app.include_router(session_router)
