from dotenv import load_dotenv
import os

# .env 로드
load_dotenv()

# API 설정
FASTAPI_HOST = os.getenv("FASTAPI_HOST", "127.0.0.1")
FASTAPI_PORT = os.getenv("FASTAPI_PORT", "8000")
API_URL = f"http://{FASTAPI_HOST}:{FASTAPI_PORT}/query"

# UI 설정
TYPING_SPEED = 0.02
MAX_HISTORY_SIZE = 50

# 스타일 설정
CUSTOM_CSS = """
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
    .error-box {
        padding: 12px;
        margin: 10px 0;
        border-radius: 8px;
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        color: #c62828;
    }
    .loading-box {
        padding: 12px;
        margin: 10px 0;
        border-radius: 8px;
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        color: #f57c00;
    }
    </style>
"""