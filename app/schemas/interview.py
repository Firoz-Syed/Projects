from pydantic import BaseModel, Field
from typing import List


class InterviewRequest(BaseModel):
    role: str = Field(..., min_length=2)
    experience: int = Field(..., ge=0)


class QuestionAnswer(BaseModel):
    question: str
    answer: str


class InterviewCategory(BaseModel):
    category: str
    items: List[QuestionAnswer]


class InterviewResponse(BaseModel):
    success: bool
    message: str
    data: List[InterviewCategory]