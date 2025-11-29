from langchain.text_splitter import CharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
import threading
from typing import List, Set, Optional

from config import (
    OPENAI_API_KEY, MAIN_PAGE_ID, CHUNK_SIZE, CHUNK_OVERLAP, 
    SEARCH_K, MAX_TOKENS, MODEL_NAME
)
from utils import compute_hash, format_notion_url
from models import ChunkData
from notion_service import NotionService

class VectorStoreService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        self.vector_store: Optional[FAISS] = None
        self.qa_chain: Optional[RetrievalQA] = None
        self.chunk_hashes: Set[str] = set()
        self.lock = threading.Lock()
        self.text_splitter = CharacterTextSplitter(
            separator="\n", 
            chunk_size=CHUNK_SIZE, 
            chunk_overlap=CHUNK_OVERLAP
        )
        self.notion_service = NotionService()

    def initialize_vector_store(self):
        """벡터 스토어를 초기화합니다."""
        print("노션 데이터 초기 로드 중...")
        try:
            all_chunks = self.notion_service.load_all_from_main(MAIN_PAGE_ID)
            
            if not all_chunks:
                print("경고: 청크가 없어 기본 텍스트로 초기화합니다.")
                all_chunks = [ChunkData(
                    text="기본 텍스트: Notion에서 데이터를 로드할 수 없습니다.",
                    source=MAIN_PAGE_ID,
                    notion_url=format_notion_url(MAIN_PAGE_ID)
                )]

            final_chunks = self._split_chunks(all_chunks)
            chunk_texts = [chunk.text for chunk in final_chunks]
            metadatas = [{"source": chunk.source, "notion_url": chunk.notion_url} for chunk in final_chunks]

            if not chunk_texts:
                chunk_texts = ["기본 텍스트: 처리할 수 있는 텍스트가 없습니다."]
                metadatas = [{"source": MAIN_PAGE_ID, "notion_url": format_notion_url(MAIN_PAGE_ID)}]

            self.chunk_hashes.update({compute_hash(text) for text in chunk_texts})
            self.vector_store = FAISS.from_texts(chunk_texts, self.embeddings, metadatas=metadatas)
            self._create_qa_chain()
            
            print(f"총 {len(final_chunks)}개의 텍스트 chunk 로드 완료.")
            
        except Exception as e:
            print(f"벡터 스토어 초기화 중 오류: {e}")
            self._create_fallback_vector_store()

    def _split_chunks(self, chunks_data: List[ChunkData]) -> List[ChunkData]:
        """텍스트 청크를 더 작은 단위로 분할합니다."""
        final_chunks = []
        
        for chunk_data in chunks_data:
            if chunk_data.text.strip():
                split_chunks = self.text_splitter.split_text(chunk_data.text)
                for split_chunk in split_chunks:
                    if split_chunk.strip():
                        final_chunks.append(ChunkData(
                            text=split_chunk,
                            source=chunk_data.source,
                            notion_url=chunk_data.notion_url
                        ))
        
        if not final_chunks:
            final_chunks = [ChunkData(
                text="기본 텍스트: 처리할 수 있는 내용이 없습니다.",
                source=MAIN_PAGE_ID,
                notion_url=format_notion_url(MAIN_PAGE_ID)
            )]
        
        return final_chunks

    def _create_fallback_vector_store(self):
        """오류 발생 시 최소한의 기본 설정으로 벡터 스토어를 생성합니다."""
        default_texts = ["기본 텍스트: 시스템 초기화 중 오류가 발생했습니다."]
        default_metadata = [{"source": MAIN_PAGE_ID, "notion_url": format_notion_url(MAIN_PAGE_ID)}]
        
        self.vector_store = FAISS.from_texts(default_texts, self.embeddings, metadatas=default_metadata)
        self._create_qa_chain()

    def _create_qa_chain(self):
        """QA 체인을 생성합니다."""
        if not self.vector_store:
            return
            
        retriever = self.vector_store.as_retriever(search_kwargs={"k": SEARCH_K})
        llm = ChatOpenAI(
            model_name=MODEL_NAME, 
            max_tokens=MAX_TOKENS, 
            openai_api_key=OPENAI_API_KEY
        )
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True
        )

    def update_vector_store(self):
        """벡터 스토어를 업데이트합니다."""
        with self.lock:
            print("노션 데이터 갱신 중...")
            try:
                new_chunks_data = self.notion_service.load_all_from_main(MAIN_PAGE_ID)
                new_chunks = self._split_chunks(new_chunks_data)
                
                added_texts = []
                added_metadatas = []
                
                for chunk in new_chunks:
                    if chunk.text.strip():
                        h = compute_hash(chunk.text)
                        if h not in self.chunk_hashes:
                            added_texts.append(chunk.text)
                            added_metadatas.append({
                                "source": chunk.source, 
                                "notion_url": chunk.notion_url
                            })
                            self.chunk_hashes.add(h)

                if added_texts:
                    print(f"{len(added_texts)}개의 새로운 chunk 추가됨.")
                    if self.vector_store:
                        self.vector_store.add_texts(added_texts, metadatas=added_metadatas)
                else:
                    print("추가된 내용 없음.")
                    
            except Exception as e:
                print(f"벡터 스토어 업데이트 중 오류: {e}")

    def query(self, question: str) -> dict:
        """질문에 대한 답변을 생성합니다."""
        with self.lock:
            if self.qa_chain is None:
                return {
                    "answer": "시스템이 아직 초기화되지 않았습니다. 잠시 후 다시 시도해주세요.", 
                    "sources": []
                }
            
            try:
                result = self.qa_chain.invoke({"query": question})
            except Exception as e:
                print(f"QA 체인 실행 중 오류: {e}")
                return {"answer": "질문 처리 중 오류가 발생했습니다.", "sources": []}

        answer = result.get("result", "해당 정보는 존재하지 않습니다.")
        sources = []
        
        for doc in result.get("source_documents", []):
            source_info = {
                "page_id": doc.metadata.get("source"),
                "notion_url": doc.metadata.get("notion_url")
            }
            sources.append(source_info)

        return {"answer": answer, "sources": sources}