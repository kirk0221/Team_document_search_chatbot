import streamlit as st
import requests
import time
from dotenv import load_dotenv
import os
import html  # HTML 특수문자 처리

# .env 로드
load_dotenv()
FASTAPI_HOST = os.getenv("FASTAPI_HOST", "127.0.0.1")
FASTAPI_PORT = os.getenv("FASTAPI_PORT", "8000")
API_URL = f"http://{FASTAPI_HOST}:{FASTAPI_PORT}/query"

# 스타일
st.markdown("""
    <style>
    .main-title {
        font-size: 2rem;
        font-weight: bold;
        color: #4A90E2;
        text-align: center;
        margin-bottom: 20px;
    }
    .question-box {
        padding: 12px;
        margin: 10px 0;
        border-radius: 8px;
        background-color: #f9f9f9;
        border-left: 4px solid #4A90E2;
    }
    .answer-box {
        padding: 12px;
        margin: 10px 0;
        border-radius: 8px;
        background-color: #e3f2fd;
        border-left: 4px solid #42a5f5;
        white-space: pre-wrap;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='main-title'>노션 기반 QA 챗봇</h1>", unsafe_allow_html=True)
st.write("질문을 입력하고 엔터키를 누르거나 질문하기 버튼을 클릭하세요.")

# 세션 상태 초기화
if "history" not in st.session_state:
    st.session_state.history = []
if "submit_question" not in st.session_state:
    st.session_state.submit_question = False
if "current_question" not in st.session_state:
    st.session_state.current_question = ""

def process_question():
    """질문을 처리하는 함수"""
    question = st.session_state.current_question.strip()
    if not question:
        return
    
    # 답변 생성 중 표시
    generating_answer_container = st.empty()
    generating_answer_container.text("답변 생성 중... ⏳")
    
    try:
        response = requests.post(API_URL, json={"question": question})
        if response.status_code == 200:
            data = response.json()
            answer = data.get("answer", "")
            sources = data.get("sources", [])

            # HTML escape 처리
            answer = html.escape(str(answer))
            sources_text = ", ".join([html.escape(str(item)) for item in sources]) if sources else "출처 없음"

            # 타이핑 효과 + 출처 표시
            answer_container = st.empty()
            full_text = ""
            for char in answer:
                full_text += char
                answer_container.markdown(
                    f"<div class='answer-box'><b>답변:</b> {full_text}<br><b>출처:</b> {sources_text}</div>",
                    unsafe_allow_html=True
                )
                time.sleep(0.02)

            # 히스토리에 추가
            st.session_state.history.insert(0, (question, answer, sources_text))
        else:
            st.error("서버 오류 발생")
    except Exception as e:
        st.error(f"오류 발생: {str(e)}")
    finally:
        generating_answer_container.empty()
        # 입력 필드 초기화
        st.session_state.current_question = ""

def on_input_change():
    """입력 필드 변경 시 호출되는 콜백"""
    if st.session_state.user_input.strip():
        st.session_state.current_question = st.session_state.user_input
        st.session_state.submit_question = True

# 질문 입력 (엔터키로 전송 가능)
user_question = st.text_input(
    "질문을 입력하세요",
    key="user_input",
    on_change=on_input_change,
    placeholder="질문을 입력하고 엔터키를 누르세요..."
)

# 엔터키가 눌렸을 때 질문 처리
if st.session_state.submit_question and st.session_state.current_question.strip():
    process_question()
    st.session_state.submit_question = False
    st.rerun()  # 페이지 새로고침으로 입력 필드 초기화

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("질문하기") and user_question.strip():
        st.session_state.current_question = user_question
        process_question()
        st.rerun()

with col2:
    if st.button("채팅 내역 삭제"):
        st.session_state.history = []
        st.rerun()

# 이전 질문과 답변 출력
if st.session_state.history:
    st.markdown("### 📝 채팅 내역")
    for i, (q, a, s) in enumerate(st.session_state.history, 1):
        st.markdown(f"<div class='question-box'><b>{i}. 질문:</b> {html.escape(str(q))}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='answer-box'><b>답변:</b> {a}<br><b>출처:</b> {s}</div>", unsafe_allow_html=True)