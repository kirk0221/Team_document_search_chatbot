import streamlit as st
import time
from typing import List
from streamlit_config import CUSTOM_CSS, TYPING_SPEED
from streamlit_models import ChatMessage

class UIComponents:
    @staticmethod
    def setup_page():
        """페이지 기본 설정을 합니다."""
        st.set_page_config(
            page_title="노션 QA 챗봇",
            page_icon="🤖",
            layout="wide"
        )
        
        st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
        st.markdown("<h1 class='main-title'>🤖 노션 기반 QA 챗봇</h1>", unsafe_allow_html=True)
        st.write("질문을 입력하고 엔터키를 누르거나 질문하기 버튼을 클릭하세요.")
    
    @staticmethod
    def show_loading_message(message: str = "답변 생성 중... ⏳"):
        """로딩 메시지를 표시합니다."""
        return st.empty()
    
    @staticmethod
    def show_error(message: str):
        """에러 메시지를 표시합니다."""
        st.markdown(
            f"<div class='error-box'>❌ {message}</div>",
            unsafe_allow_html=True
        )
    
    @staticmethod
    def show_typing_effect(answer: str, sources_text: str, container) -> str:
        """타이핑 효과로 답변을 표시합니다."""
        full_text = ""
        for char in answer:
            full_text += char
            container.markdown(
                f"<div class='answer-box'><b>🤖 답변:</b> {full_text}<br><b>📚 출처:</b> {sources_text}</div>",
                unsafe_allow_html=True
            )
            time.sleep(TYPING_SPEED)
        return full_text
    
    @staticmethod
    def display_chat_history(history: List[ChatMessage]):
        """채팅 히스토리를 표시합니다."""
        if not history:
            return
            
        st.markdown("### 📝 채팅 내역")
        for i, message in enumerate(history, 1):
            st.markdown(
                f"<div class='question-box'><b>{i}. 🙋‍♀️ 질문:</b> {message.question}</div>",
                unsafe_allow_html=True
            )
            st.markdown(
                f"<div class='answer-box'><b>🤖 답변:</b> {message.answer}<br><b>📚 출처:</b> {message.sources_text}</div>",
                unsafe_allow_html=True
            )
    
    @staticmethod
    def create_input_section():
        """질문 입력 섹션을 생성합니다."""
        return st.text_input(
            "질문을 입력하세요",
            key="user_input",
            placeholder="질문을 입력하고 엔터키를 누르세요...",
            help="엔터키를 누르면 바로 질문이 전송됩니다."
        )
    
    @staticmethod
    def create_button_section():
        """버튼 섹션을 생성합니다."""
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            ask_button = st.button("🚀 질문하기", use_container_width=True)
        
        with col2:
            clear_button = st.button("🗑️ 내역 삭제", use_container_width=True)
        
        with col3:
            check_health = st.button("🔍 서버 상태 확인", use_container_width=True)
        
        return ask_button, clear_button, check_health

    
    @staticmethod
    def show_server_status(is_healthy: bool):
        """서버 상태를 표시합니다."""
        if is_healthy:
            st.success("✅ API 서버가 정상적으로 작동 중입니다.")
        else:
            st.error("❌ API 서버에 연결할 수 없습니다. 서버 상태를 확인해주세요.")
    
    @staticmethod
    def show_sidebar_info():
        """사이드바에 정보를 표시합니다."""
        with st.sidebar:
            st.markdown("### ℹ️ 사용 방법")
            st.markdown("""
            1. 질문을 입력창에 작성
            2. 엔터키를 누르거나 '질문하기' 버튼 클릭
            3. AI가 Notion 데이터를 기반으로 답변 생성
            4. 출처 정보와 함께 답변 확인
            """)
            
            st.markdown("### 🔧 기능")
            st.markdown("""
            - 실시간 타이핑 효과
            - 채팅 내역 관리
            - 출처 정보 제공
            - 서버 상태 확인
            """)
            
            st.markdown("### 💡 팁")
            st.markdown("""
            - 구체적인 질문일수록 정확한 답변을 받을 수 있습니다
            - 여러 개념을 한 번에 묻기보다는 나누어 질문해보세요
            """)