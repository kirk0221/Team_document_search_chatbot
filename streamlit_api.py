import requests
from typing import Optional
from streamlit_config import API_URL
from streamlit_models import APIResponse

class APIService:
    def __init__(self):
        self.api_url = API_URL
        
    def send_question(self, question: str) -> Optional[APIResponse]:
        """질문을 API 서버로 전송하고 응답을 받습니다."""
        try:
            response = requests.post(
                self.api_url, 
                json={"question": question},
                timeout=90
            )
            
            if response.status_code == 200:
                data = response.json()
                return APIResponse.from_dict(data)
            else:
                print(f"API 오류: HTTP {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print("API 요청 시간 초과")
            return None
        except requests.exceptions.ConnectionError:
            print("API 서버에 연결할 수 없습니다")
            return None
        except Exception as e:
            print(f"API 요청 중 오류 발생: {str(e)}")
            return None
    
    def check_health(self) -> bool:
        """API 서버 상태를 확인합니다."""
        try:
            health_url = self.api_url.replace("/query", "/health")
            response = requests.get(health_url, timeout=5)
            return response.status_code == 200
        except:
            return False