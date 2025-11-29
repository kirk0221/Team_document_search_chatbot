# Notion MCP QA 챗봇

Notion 페이지의 내용을 기반으로 질문 답변을 제공하는 FastAPI + Streamlit 기반 챗봇입니다.

## 기능

### FastAPI 백엔드

- Notion 페이지와 데이터베이스의 내용을 자동으로 수집
- OpenAI GPT를 이용한 질문 답변
- FAISS 벡터 스토어를 활용한 의미적 검색
- 1시간마다 자동으로 Notion 데이터 갱신
- RESTful API 제공

### Streamlit 프론트엔드

- 직관적인 웹 인터페이스
- 실시간 타이핑 효과
- 채팅 히스토리 관리
- 출처 정보 제공
- 서버 상태 확인 기능

## 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env.example`을 참고하여 `.env` 파일을 생성하고 필요한 값들을 설정합니다:

```bash
cp .env.example .env
```

필요한 환경변수:

- `OPENAI_API_KEY`: OpenAI API 키
- `NOTION_API_KEY`: Notion Integration Token
- `MAIN_PAGE_ID`: 수집할 메인 Notion 페이지 ID
- `FASTAPI_HOST`: FastAPI 서버 호스트 (기본: 127.0.0.1)
- `FASTAPI_PORT`: FastAPI 서버 포트 (기본: 8000)

### 3. 애플리케이션 실행

**1단계: FastAPI 백엔드 서버 실행**

```bash
python main.py
```

또는

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

**2단계: Streamlit 프론트엔드 실행 (새 터미널에서)**

```bash
streamlit run streamlit_app.py
```

## 사용법

1. 브라우저에서 `http://localhost:8501`로 접속
2. 질문을 입력창에 작성
3. 엔터키를 누르거나 '질문하기' 버튼 클릭
4. AI가 Notion 데이터를 기반으로 답변 생성
5. 출처 정보와 함께 답변 확인

## API 사용법 (직접 호출)

### 질문하기

```http
POST /query
Content-Type: application/json

{
  "question": "여기에 질문을 입력하세요"
}
```

**응답:**

```json
{
  "answer": "답변 내용",
  "sources": [
    {
      "page_id": "페이지 ID",
      "notion_url": "https://notion.so/..."
    }
  ]
}
```

### 상태 확인

```http
GET /health
```

**응답:**

```json
{
  "status": "healthy",
  "vector_store_initialized": true,
  "qa_chain_ready": true
}
```

## 프로젝트 구조

```
notion-chatbot/
├── # FastAPI 백엔드
├── main.py                      # FastAPI 애플리케이션 메인 파일
├── config.py                    # 환경 설정 및 상수 정의
├── models.py                    # Pydantic 데이터 모델
├── utils.py                     # 유틸리티 함수들
├── notion_service.py            # Notion API 서비스 클래스
├── vector_service.py            # 벡터 스토어 관리 서비스
├── scheduler_service.py         # 스케줄링 서비스
├── requirements.txt             # FastAPI 의존성 패키지
├──
├── # Streamlit 프론트엔드
├── streamlit_app.py             # Streamlit 메인 애플리케이션
├── streamlit_config.py          # Streamlit 설정
├── streamlit_models.py          # Streamlit 데이터 모델
├── streamlit_api.py             # API 통신 서비스
├── streamlit_ui.py              # UI 컴포넌트
├── streamlit_session.py         # 세션 상태 관리
├── streamlit_requirements.txt   # Streamlit 의존성 패키지
├──
├── # 공통 파일
├── .env.example                 # 환경변수 예제 파일
└── README.md                    # 프로젝트 문서
```

## 주요 구성 요소

### NotionService

- Notion API를 통해 페이지와 데이터베이스 내용을 수집
- 재귀적으로 하위 페이지들을 탐색
- 다양한 Notion 속성 타입 지원

### VectorStoreService

- FAISS를 이용한 벡터 스토어 관리
- 텍스트 청킹 및 임베딩 생성
- OpenAI GPT를 이용한 질문 답변 체인 구성

### SchedulerService

- APScheduler를 이용한 주기적 데이터 갱신
- 기본 1시간마다 Notion 데이터 업데이트

## 설정 변경

`config.py` 파일에서 다음 설정들을 변경할 수 있습니다:

- `MAX_DEPTH`: 페이지 탐색 최대 깊이 (기본: 10)
- `CHUNK_SIZE`: 텍스트 청크 크기 (기본: 1000)
- `SEARCH_K`: 검색 결과 개수 (기본: 5)
- `MODEL_NAME`: 사용할 OpenAI 모델 (기본: "gpt-4-turbo")
- `UPDATE_INTERVAL_HOURS`: 데이터 갱신 주기 (기본: 1시간)

## 주의사항

- Notion Integration에 적절한 권한이 설정되어야 합니다
- OpenAI API 사용량에 따른 비용이 발생할 수 있습니다
- 대량의 Notion 페이지가 있는 경우 초기 로딩에 시간이 걸릴 수 있습니다

## 라이센스

MIT License
