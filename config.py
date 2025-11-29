from dotenv import load_dotenv
import os

# .env 로드
load_dotenv()

# 환경 변수
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
MAIN_PAGE_ID = os.getenv("MAIN_PAGE_ID")

# 설정 값들
MAX_DEPTH = 10
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 0
SEARCH_K = 5
MAX_TOKENS = 512
MODEL_NAME = "gpt-4-turbo"
PAGE_SIZE = 100
UPDATE_INTERVAL_HOURS = 1