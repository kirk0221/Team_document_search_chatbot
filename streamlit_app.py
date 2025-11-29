import streamlit as st
from streamlit_ui import UIComponents
from streamlit_session import SessionManager
from streamlit_api import APIService

class StreamlitApp:
    def __init__(self):
        self.ui = UIComponents()
        self.session = SessionManager()
        self.api = APIService()
    
    def run(self):
        """애플리케이션을 실행합니다."""
        # 페이지 설정
        self.ui.setup_page()
        
        # 세션 초기화
        self.session.initialize_session()
        
        # 사이드바 정보
        self.ui.show_sidebar_info()
        
        # 메인 인터페이스
        self._render_main_interface()
        
        # 채팅 히스토리 표시
        self._render_chat_history()
    
    def _render_main_interface(self):
        """메인 인터페이스를 렌더링합니다."""
        # 질문 입력
        user_question = self.ui.create_input_section()
        
        # 엔터키로 질문 처리
        if user_question and user_question != st.session_state.get("last_processed_question", ""):
            st.session_state.last_processed_question = user_question
            self._process_question(user_question)
        
        # 버튼 섹션
        ask_button, clear_button, check_health = self.ui.create_button_section()
        if check_health:  # 서버 상태 확인 버튼이 클릭된 경우
            is_healthy = self.api.check_health()
            self.ui.show_server_status(is_healthy)
            return
        
        # 질문하기 버튼 처리
        if ask_button and user_question.strip():
            self._process_question(user_question)
        
        # 내역 삭제 버튼 처리
        if clear_button:
            self.session.clear_history()
            st.rerun()
    
    def _process_question(self, question: str):
        """질문을 처리합니다."""
        question = question.strip()
        if not question:
            return

        # 처리 중 상태 설정
        self.session.set_processing(True)

        # 로딩 메시지 표시
        loading_container = self.ui.show_loading_message()
        loading_container.markdown(
            "<div class='loading-box'>🔄 답변 생성 중... 잠시만 기다려주세요.</div>",
            unsafe_allow_html=True
        )

        try:
            # API 호출
            response = self.api.send_question(question)

            if response:
                # sources를 문자열로 안전하게 변환
                sources_text_list = []
                for s in response.sources:
                    if isinstance(s, dict):
                        # dict일 경우 notion_url을 우선 사용, 없으면 str(s)
                        sources_text_list.append(s.get("notion_url", str(s)))
                    else:
                        sources_text_list.append(str(s))
                sources_display = ", ".join(sources_text_list) if sources_text_list else "출처 없음"

                # 타이핑 효과로 답변 표시
                print("API 응답:", response.answer, sources_text_list)  # 디버깅용 로그
                answer_container = st.empty()
                final_answer = self.ui.show_typing_effect(
                    response.answer,
                    sources_display,
                    answer_container
                )

                # 히스토리에 추가
                self.session.add_to_history(question, final_answer, sources_text_list)

            else:
                self.ui.show_error("서버에서 응답을 받을 수 없습니다. 잠시 후 다시 시도해주세요.")

        except Exception as e:
            self.ui.show_error(f"오류가 발생했습니다: {str(e)}")

        finally:
            # 로딩 메시지 제거 및 상태 초기화
            loading_container.empty()
            self.session.set_processing(False)
            self.session.clear_current_question()

            
    
    def _render_chat_history(self):
        """채팅 히스토리를 렌더링합니다."""
        history = self.session.get_history()
        self.ui.display_chat_history(history)

def main():
    """메인 함수"""
    app = StreamlitApp()
    app.run()

if __name__ == "__main__":
    main()