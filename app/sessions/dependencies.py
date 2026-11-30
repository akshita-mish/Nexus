from fastapi import Cookie, HTTPException, status
from app.sessions.service import validate_session


# Cookie helps to extract date or session id from the browser cookie
async def get_current_session(session_id: str | None = Cookie(default=None)):
    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Session Not Found"
        )

    session_data = validate_session(session_id)
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Session Not Found"
        )
    return session_data
