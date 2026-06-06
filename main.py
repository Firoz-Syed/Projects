from fastapi import FastAPI

from app.api.interview import router as interview_router

app = FastAPI(
    title="AI Interview Agent",
    version="1.0.0",
)

app.include_router(interview_router)


@app.get("/")
async def health_check():
    return {
        "success": True,
        "message": "AI Interview Agent Running",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
