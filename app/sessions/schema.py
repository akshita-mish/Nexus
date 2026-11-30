from pydantic import BaseModel, EmailStr


class SessionLogin(BaseModel):
    email: EmailStr
    password: str
