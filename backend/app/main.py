from fastapi import FastAPI

app = FastAPI(title="Atlas")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
