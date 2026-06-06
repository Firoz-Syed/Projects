from fastapi import APIRouter

from app.schemas.interview_schema import (
    InterviewRequest,
    InterviewResponse,
)
from app.services.interview_service import InterviewService

router = APIRouter(
    prefix="/interview",
    tags=["Interview Agent"]
)


@router.post(
    "/generate",
    response_model=InterviewResponse
)
def generate_interview_questions(
    request: InterviewRequest
):

    result = InterviewService.generate_questions(
        role=request.role,
        experience=request.experience
    )

    return InterviewResponse(
        success=True,
        data=result
    )