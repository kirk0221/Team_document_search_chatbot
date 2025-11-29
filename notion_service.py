from notion_client import Client, APIResponseError
from typing import Dict, List, Any
from config import NOTION_API_KEY, MAX_DEPTH, PAGE_SIZE
from utils import extract_plain_text, format_notion_url
from models import PageObject, DatabaseObject, RowData, ChunkData

class NotionService:
    def __init__(self):
        self.client = Client(auth=NOTION_API_KEY)

    def get_page_content(self, page_id: str, depth: int = 0) -> Dict[str, Any]:
        """페이지와 하위 페이지/DB를 재귀적으로 가져와 객체로 반환"""
        if depth > MAX_DEPTH:
            return {"id": page_id, "text": ""}

        page_obj = {"id": page_id, "text": "", "blocks": [], "databases": []}
        
        try:
            blocks = self.client.blocks.children.list(block_id=page_id, page_size=PAGE_SIZE)["results"]
        except APIResponseError as e:
            print(f"페이지 접근 실패 (ID={page_id}): {e}")
            return page_obj

        for block in blocks:
            block_text = self._extract_block_text(block)
            if block_text:
                page_obj["text"] += block_text + "\n"
                page_obj["blocks"].append({"type": block["type"], "text": block_text})

            # 하위 페이지 처리
            if block["type"] == "child_page":
                child = self.get_page_content(block["id"], depth + 1)
                page_obj["blocks"].append(child)
                page_obj["text"] += child.get("text", "")

            # 하위 데이터베이스 처리
            if block["type"] == "child_database":
                try:
                    db_obj = self.get_database_content(block["id"])
                    page_obj["databases"].append(db_obj)
                    for row in db_obj.get("rows", []):
                        for val in row.get("properties", {}).values():
                            page_obj["text"] += str(val) + "\n"
                except Exception as e:
                    print(f"하위 데이터베이스 처리 실패 (ID={block['id']}): {e}")
                    continue

        return page_obj

    def _extract_block_text(self, block: Dict[str, Any]) -> str:
        """블록에서 텍스트를 추출합니다."""
        block_type = block["type"]
        if block_type in block and "text" in block[block_type]:
            return extract_plain_text(block[block_type]["text"])
        return ""

    def get_database_content(self, database_id: str) -> Dict[str, Any]:
        """Database 전체 row를 안전하게 가져와 객체로 반환"""
        db_obj = {"id": database_id, "rows": []}
        
        try:
            # 데이터베이스 메타데이터 확인
            db_meta = self.client.databases.retrieve(database_id=database_id)
            db_title = ""
            if db_meta.get("title") and len(db_meta["title"]) > 0:
                db_title = db_meta["title"][0].get("plain_text", "")
            
            print(f"데이터베이스 쿼리 시작: {db_title} (ID: {database_id})")
            
            next_cursor = None
            total_rows = 0
            
            while True:
                response = self.client.databases.query(
                    database_id=database_id, 
                    start_cursor=next_cursor, 
                    page_size=PAGE_SIZE
                )
                results = response.get("results", [])
                next_cursor = response.get("next_cursor")
                total_rows += len(results)

                for row in results:
                    row_data = self._process_database_row(row)
                    db_obj["rows"].append(row_data)

                if not next_cursor:
                    break
                    
            print(f"데이터베이스 쿼리 완료: {db_title}, 총 {total_rows}개 행")
            
        except APIResponseError as e:
            self._handle_database_error(e, database_id)
        except Exception as e:
            print(f"Database 처리 중 오류 (ID={database_id}): {e}")

        return db_obj

    def _process_database_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """데이터베이스 행을 처리합니다."""
        row_data = {"id": row["id"], "properties": {}}
        props = row.get("properties", {})
        
        for key, val in props.items():
            prop_type = val.get("type")
            try:
                row_data["properties"][key] = self._extract_property_value(val, prop_type)
            except Exception as prop_error:
                print(f"속성 처리 실패 (key={key}, type={prop_type}): {prop_error}")
                row_data["properties"][key] = ""
                
        return row_data

    def _extract_property_value(self, val: Dict[str, Any], prop_type: str) -> Any:
        """속성 값을 타입에 따라 추출합니다."""
        if prop_type == "title":
            return extract_plain_text(val.get("title", []))
        elif prop_type == "rich_text":
            return extract_plain_text(val.get("rich_text", []))
        elif prop_type == "number":
            return val.get("number")
        elif prop_type == "select" and val.get("select"):
            return val["select"]["name"]
        elif prop_type == "multi_select":
            return [s["name"] for s in val.get("multi_select", [])]
        elif prop_type == "date" and val.get("date"):
            return val["date"].get("start")
        elif prop_type == "checkbox":
            return val.get("checkbox", False)
        elif prop_type == "url":
            return val.get("url", "")
        elif prop_type == "email":
            return val.get("email", "")
        elif prop_type == "phone_number":
            return val.get("phone_number", "")
        elif prop_type == "files":
            files = val.get("files", [])
            return [f.get("name", "") for f in files]
        elif prop_type == "created_time":
            return val.get("created_time", "")
        elif prop_type == "last_edited_time":
            return val.get("last_edited_time", "")
        elif prop_type in ["created_by", "last_edited_by"] and val.get(prop_type):
            user = val[prop_type]
            return user.get("name", user.get("id", ""))
        elif prop_type == "formula" and val.get("formula"):
            return self._extract_formula_value(val["formula"])
        elif prop_type == "rollup" and val.get("rollup"):
            return self._extract_rollup_value(val["rollup"])
        elif prop_type == "people":
            people = val.get("people", [])
            return [p.get("name", p.get("id", "")) for p in people]
        elif prop_type == "relation":
            relations = val.get("relation", [])
            return [r.get("id", "") for r in relations]
        else:
            return str(val.get(prop_type, ""))

    def _extract_formula_value(self, formula: Dict[str, Any]) -> Any:
        """Formula 속성 값을 추출합니다."""
        formula_type = formula.get("type")
        if formula_type == "string":
            return formula.get("string", "")
        elif formula_type == "number":
            return formula.get("number")
        elif formula_type == "boolean":
            return formula.get("boolean", False)
        elif formula_type == "date" and formula.get("date"):
            return formula["date"].get("start", "")
        return ""

    def _extract_rollup_value(self, rollup: Dict[str, Any]) -> Any:
        """Rollup 속성 값을 추출합니다."""
        rollup_type = rollup.get("type")
        if rollup_type == "array":
            return rollup.get("array", [])
        elif rollup_type == "number":
            return rollup.get("number")
        return ""

    def _handle_database_error(self, error: APIResponseError, database_id: str):
        """데이터베이스 오류를 처리합니다."""
        error_msg = str(error)
        if "does not contain any data sources accessible" in error_msg:
            print(f"Database 권한 없음 (ID={database_id}): 이 데이터베이스는 통합에 공유되지 않았거나 데이터가 없습니다.")
        elif "Could not find database" in error_msg:
            print(f"Database 찾을 수 없음 (ID={database_id}): 데이터베이스가 삭제되었거나 ID가 잘못되었습니다.")
        else:
            print(f"Database 접근 실패 (ID={database_id}): {error}")

    def load_all_from_main(self, main_id: str) -> List[ChunkData]:
        """Main Page에서 모든 페이지/DB를 재귀적으로 탐색 후 텍스트 청크로 반환"""
        main_obj = self.get_page_content(main_id)
        all_chunks_data = self._collect_page_data(main_obj, main_id)

        if not all_chunks_data:
            print(f"경고: 메인 페이지 (ID={main_id})에서 텍스트를 찾을 수 없습니다.")
            all_chunks_data = [ChunkData(
                text="기본 텍스트: Notion 페이지에서 내용을 로드할 수 없습니다.",
                source=main_id,
                notion_url=format_notion_url(main_id)
            )]

        return all_chunks_data

    def _collect_page_data(self, page_obj: Dict[str, Any], page_id: str) -> List[ChunkData]:
        """페이지 객체에서 텍스트와 메타데이터를 수집"""
        chunks_data = []
        
        if page_obj.get("text", "").strip():
            chunks_data.append(ChunkData(
                text=page_obj["text"],
                source=page_id,
                notion_url=format_notion_url(page_id)
            ))
        
        # 하위 페이지들 처리
        for block in page_obj.get("blocks", []):
            if isinstance(block, dict) and block.get("id") and block.get("text"):
                sub_chunks = self._collect_page_data(block, block["id"])
                chunks_data.extend(sub_chunks)
        
        # 데이터베이스들 처리
        for db in page_obj.get("databases", []):
            if db.get("id") and db.get("rows"):
                db_text = ""
                for row in db["rows"]:
                    for key, val in row.get("properties", {}).items():
                        if val and str(val).strip():
                            db_text += f"{key}: {str(val)}\n"
                if db_text.strip():
                    chunks_data.append(ChunkData(
                        text=db_text,
                        source=db["id"],
                        notion_url=format_notion_url(db["id"])
                    ))
        
        return chunks_data