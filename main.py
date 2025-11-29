from fastapi import FastAPI
import threading

from models import Query, QueryResponse
from vector_service import VectorStoreService
from scheduler_service import SchedulerService

# FastAPI 초기화
app = FastAPI(title="Notion MCP QA 챗봇")

# 서비스 초기화
vector_service = VectorStoreService()
scheduler_service = SchedulerService(vector_service)

def background_initialize():
    """백그라운드에서 벡터 스토어를 초기화합니다."""
    try:
        vector_service.initialize_vector_store()
    except Exception as e:
        print(f"백그라운드 벡터 스토어 초기화 실패: {e}")

# 백그라운드 초기화 및 스케줄러 시작
threading.Thread(target=background_initialize, daemon=True).start()
scheduler_service.start()

@app.post("/query", response_model=QueryResponse)
def answer_question(query: Query):
    """질문에 대한 답변을 반환합니다."""
    if not query.question.strip():
        return QueryResponse(answer="질문을 입력해주세요.")
    
    result = vector_service.query(query.question)
    return QueryResponse(**result)

@app.get("/health")
def health_check():
    """서비스 상태를 확인합니다."""
    return {
        "status": "healthy",
        "vector_store_initialized": vector_service.vector_store is not None,
        "qa_chain_ready": vector_service.qa_chain is not None
    }

@app.on_event("shutdown")
def shutdown_event():
    """애플리케이션 종료 시 스케줄러를 중지합니다."""
    scheduler_service.stop()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)