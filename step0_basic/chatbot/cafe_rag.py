"""v3 RAG 단계: data/docs 문서를 조각내 벡터 저장소에 넣고, 질문과 비슷한 조각을 찾는다.

1. 나누기(chunking): 문서를 400자 안팎의 조각으로 나눈다 (제목 '## ' 단위를 먼저 살린다)
2. 임베딩: 조각마다 의미를 숫자 벡터로 바꾼다 (OpenAI 임베딩 모델)
3. 저장: 벡터를 메모리 안의 벡터 저장소(InMemoryVectorStore)에 넣는다
4. 검색: 질문도 벡터로 바꿔 가장 비슷한 조각 k개를 찾는다
"""

from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from chatbot.common import DATA_DIR, get_embeddings


DOCS_DIR = DATA_DIR / "docs"


def build_store() -> InMemoryVectorStore:
    docs = [
        Document(page_content=path.read_text(encoding="utf-8"), metadata={"source": path.name})
        for path in sorted(DOCS_DIR.glob("*.md"))
    ]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=50,
        separators=["\n## ", "\n\n", "\n", " "],
    )
    chunks = splitter.split_documents(docs)
    for chunk in chunks:
        title = Path(chunk.metadata["source"]).stem
        chunk.page_content = f"[{title}]\n{chunk.page_content}"
    return InMemoryVectorStore.from_documents(chunks, get_embeddings())


def search(store: InMemoryVectorStore, question: str, k: int = 4) -> list[Document]:
    return store.similarity_search(question, k=k)


def format_docs(docs: list[Document]) -> str:
    return "\n\n".join(f"(출처: {doc.metadata['source']})\n{doc.page_content}" for doc in docs)
