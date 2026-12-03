# 3단계-1: 문서 검색 모듈 만들기 (chatbot/cafe_rag.py)

`data/docs`의 문서를 조각내 벡터로 바꿔 두고, 질문과 뜻이 가까운 조각을 찾는 `chatbot/cafe_rag.py`를 새로 만들어 줘. 이 파일 하나만 만든다.

## 요구사항
- 맨 위 설명(docstring):
```text
v3 RAG 단계: data/docs 문서를 조각내 벡터 저장소에 넣고, 질문과 비슷한 조각을 찾는다.

1. 나누기(chunking): 문서를 400자 안팎의 조각으로 나눈다 (제목 '## ' 단위를 먼저 살린다)
2. 임베딩: 조각마다 의미를 숫자 벡터로 바꾼다 (OpenAI 임베딩 모델)
3. 저장: 벡터를 메모리 안의 벡터 저장소(InMemoryVectorStore)에 넣는다
4. 검색: 질문도 벡터로 바꿔 가장 비슷한 조각 k개를 찾는다
```
- `DOCS_DIR = DATA_DIR / "docs"` (`from chatbot.common import DATA_DIR, get_embeddings`)
- `build_store() -> InMemoryVectorStore`
  1. `DOCS_DIR`의 `*.md` 파일을 이름 순서로 읽어 `Document(page_content=내용, metadata={"source": 파일 이름})`로 만든다.
  2. `RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50, separators=["\n## ", "\n\n", "\n", " "])`로 나눈다 (`langchain_text_splitters`).
  3. 조각마다 내용 앞에 `[파일 이름에서 .md를 뺀 것]` 한 줄을 붙인다. 예: `[04_겨울시즌_메뉴_이벤트]\n...`
  4. `InMemoryVectorStore.from_documents(조각들, get_embeddings())`로 저장소를 만들어 돌려준다 (`langchain_core.vectorstores`).
- `search(store, question, k=4) -> list[Document]`: `store.similarity_search(question, k=k)`
- `format_docs(docs) -> str`: 조각마다 `(출처: 파일 이름)` 줄 다음에 내용을 쓰고, 조각 사이는 빈 줄 하나로 잇는다.
- 별도 벡터 DB(Chroma, FAISS 등)는 쓰지 않는다. requirements.txt도 고치지 않는다.

## 확인
아래 명령이 `17`과, `03_디저트_상세.md`가 들어 있는 파일 이름 목록을 출력하는지 확인한다 (OpenAI 임베딩을 부른다).
```
python -c "from chatbot.cafe_rag import build_store, search; s=build_store(); print(len(s.store)); print([d.metadata['source'] for d in search(s, '뉴욕 치즈케이크에 견과류 들어가요?')])"
```

## 끝나면
- 바꾸거나 만든 파일 이름과 확인 결과를 3줄 이내로 알려 줘.
- 요구사항에 없는 기능, 파일, 패키지는 추가하지 마. 모호한 점이 있으면 추측하지 말고 물어봐 줘.
