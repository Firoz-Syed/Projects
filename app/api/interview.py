from fastapi import APIRouter, HTTPException

from app.schemas.interview import (
    InterviewRequest,
    InterviewResponse,
)
from app.service.interview import InterviewService

router = APIRouter(
    prefix="/api/v1/interview",
    tags=["Interview Agent"],
)


@router.post(
    "/generate",
    response_model=InterviewResponse,
)
async def generate_interview_questions(
    request: InterviewRequest,
):
    try:
        result = InterviewService.generate_questions(
            role=request.role,
            experience=request.experience,
        )

        return InterviewResponse(
            success=True,
            message="Interview questions generated successfully",
            data=result,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )