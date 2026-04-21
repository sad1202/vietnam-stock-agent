from fastapi import APIRouter, HTTPException

from app.schemas.response import QueryRequest, QueryResponse
from app.agents.orchestrator import answer_user_query_text


router = APIRouter(prefix="/query", tags=["query"])


@router.post("/", response_model=QueryResponse)
def query_agent(request: QueryRequest):
    try:
        answer = answer_user_query_text(request.question)

        return QueryResponse(question=request.question, answer=answer)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


