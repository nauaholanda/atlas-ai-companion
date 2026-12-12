from fastapi import FastAPI

from app.routers.workspace_chat import router as workspace_chat_router

app = FastAPI(title="Atlas")
app.include_router(workspace_chat_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
