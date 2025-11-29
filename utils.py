import hashlib

def compute_hash(text: str) -> str:
    """텍스트의 MD5 해시를 계산합니다."""
    return hashlib.md5(text.encode("utf-8")).hexdigest()

def extract_plain_text(rich_text_list):
    """Notion의 rich_text 리스트에서 plain text를 추출합니다."""
    if not rich_text_list:
        return ""
    return "".join([t.get("plain_text", "") for t in rich_text_list])

def format_notion_url(page_id: str) -> str:
    """페이지 ID를 Notion URL 형식으로 변환합니다."""
    return f"https://notion.so/{page_id.replace('-', '')}"