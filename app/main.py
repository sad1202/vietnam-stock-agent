from fastapi import FastAPI

from app.api.routes.query import router as query_router


app = FastAPI(
    title="Vietnam Stock Agent API",
    description="Agent hỗ trợ tra cứu và phân tích cổ phiếu Việt Nam",
    version="0.1.0"
)

app.include_router(query_router)


@app.get("/")
def root():
    return {
        "message": "Vietnam Stock Agent API is running"
    }