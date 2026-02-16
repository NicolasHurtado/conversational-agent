from typing import Optional

from pydantic import BaseModel


class MessageRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class MessageResponse(BaseModel):
    role: str
    content: str


class SessionResponse(BaseModel):
    session_id: str
    messages: list[MessageResponse]
