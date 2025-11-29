import streamlit as st
from typing import List
from streamlit_config import MAX_HISTORY_SIZE
from streamlit_models import ChatMessage

class SessionManager:
    @staticmethod
    def initialize_session():
        """세션 상태를 초기화합니다."""
        if "history" not in st.session_state:
            st.session_state.history = []
        if "submit_question" not in st.session_state:
            st.session_state.submit_question = False
        if "current_question" not in st.session_state:
            st.session_state.current_question = ""
        if "processing" not in st.session_state:
            st.session_state.processing = False
    
    @staticmethod
    def add_to_history(question: str, answer: str, sources: List[str]):
        """채팅 히스토리에 새로운 메시지를 추가합니다."""
        message = ChatMessage(
            question=question,
            answer=answer,
            sources=sources
        )
        
        # 히스토리 크기 제한
        if len(st.session_state.history) >= MAX_HISTORY_SIZE:
            st.session_state.history.pop()
        
        st.session_state.history.insert(0, message)
    
    @staticmethod
    def clear_history():
        """채팅 히스토리를 삭제합니다."""
        st.session_state.history = []
    
    @staticmethod
    def get_history() -> List[ChatMessage]:
        """채팅 히스토리를 반환합니다."""
        return st.session_state.history
    
    @staticmethod
    def set_current_question(question: str):
        """현재 질문을 설정합니다."""
        st.session_state.current_question = question
    
    @staticmethod
    def get_current_question() -> str:
        """현재 질문을 반환합니다."""
        return st.session_state.current_question
    
    @staticmethod
    def set_processing(processing: bool):
        """처리 중 상태를 설정합니다."""
        st.session_state.processing = processing
    
    @staticmethod
    def is_processing() -> bool:
        """현재 처리 중인지 확인합니다."""
        return st.session_state.processing
    
    @staticmethod
    def clear_current_question():
        """현재 질문을 초기화합니다."""
        st.session_state.current_question = ""