from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    category: str | None = None


class AnswerSource(BaseModel):
    id: str
    title: str


class AskResponse(BaseModel):
    answer: str
    sources: list[AnswerSource]
    answer_mode: str
