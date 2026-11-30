from fastapi import APIRouter, HTTPException, status, Response
from app.sessions.schema import SessionLogin
from app.sessions.service import create_session
from app.users.service import verify_user_credentials
from app.users.schemas import UserLogin

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post("/login")
async def session_login(data: SessionLogin, response: Response):
    try:
        user = await verify_user_credentials(
            UserLogin(email=data.email, password=data.password)
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    session_id = await create_session(str(user["_id"]))

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=False,  # True in production with HTTPS
        samesite="lax",
        max_age=30 * 60,
    )
    return {"message": "Session created successfully"}
