from pydantic import BaseModel


class InputModel(BaseModel):
    question: str
    session_id: str