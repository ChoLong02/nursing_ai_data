# 모아카페 QnA 챗봇 — AI 코딩 도우미 안내

이 프로젝트는 대학원 특강 실습용이다. 가상의 카페 '모아카페'의 손님 질문에 답하는 챗봇을 단계별로 고도화하면서, 단계마다 답변 품질 점수가 오르는지 확인한다.
수강생은 코딩 비전공자다. 수강생은 코드를 직접 쓰지 않고 여러분(AI 코딩 도우미)에게 말로 요청한다.
(AGENTS.md, CLAUDE.md, GEMINI.md는 내용이 같다. 어떤 코딩 도우미를 써도 같은 안내를 읽게 하려는 것이다.)

실습 자료는 단계별 폴더로 나뉜다: `step0_basic`(v0), `step1_prompt`(v0~v1), `step2_rules`(v0~v2), `step3_rag`(v0~v3).
지금 폴더에 어느 단계까지 있는지는 `chatbot/versions/`의 파일을 보면 안다. 다음 단계는 그다음 번호의 새 파일로 만든다.

## 수강생과 대화하는 법

- 쉬운 한국어로 답한다. 전문 용어는 처음 나올 때 한 줄로 풀어 쓴다.
- 코드를 고친 뒤에는 무엇을 왜 바꿨는지 3줄 이내로 설명하고, 확인 방법(앱의 어느 탭에서 무엇을 보면 되는지)을 알려 준다.
- 요청이 모호하면 추측해서 크게 바꾸지 말고 한 번 물어본다.
- 수강생은 `prompts/` 폴더의 요청문을 그대로 붙여 넣는다. 요청문에 적힌 파일 이름, 함수 이름, 문구, 숫자를 정확히 지키고, 요청문에 없는 기능·파일·패키지는 더하지 않는다. 모든 수강생이 같은 코드를 얻게 하려는 것이다.

## 실습 단계

| 단계 | 파일 | 하는 일 |
|---|---|---|
| v0 기본 | `chatbot/versions/v0_basic.py` | 시스템 프롬프트 한 줄 |
| v1 프롬프트 | `chatbot/versions/v1_prompt.py` | 역할·답변 규칙·매장 정보(`data/basic_info.md`)·답변 예시를 넣은 프롬프트 |
| v2 규칙 기반 | `chatbot/versions/v2_rules.py` | 안전 규칙, FAQ 고정 답(`data/staff_notes.md` 등으로 예상 질문과 답을 만들어 `data/faq.json`에 저장, 수강생이 검수), 가격 계산·영업 확인·배달·스탬프·메뉴 추천은 코드 도구로(`data/menu.json`, `data/store_rules.json`) |
| v3 RAG | `chatbot/versions/v3_rag.py` | `data/docs/` 문서를 검색해 근거를 붙여 답하기 |

## 구조

```
app.py                   웹 화면 (채팅 / 비교 / 평가 / 구조 탭)
chatbot/common.py        LLM 연결(get_llm, get_embeddings), 데이터 읽기(read_text, read_json), 대화 상태(ChatState)
chatbot/versions/        단계별 챗봇. v*.py 파일을 앱이 자동으로 찾는다
data/basic_info.md       매장 기본 정보와 메뉴·가격 목록
data/menu.json           메뉴별 가격(사이즈별)·카페인·단맛·우유·비건·인기·배달 여부
data/store_rules.json    영업시간, 옵션 가격, 텀블러 할인, 배달 규칙, 스탬프 규칙
data/staff_notes.md      직원용 응대 메모 (예상 질문과 답(FAQ)을 만들 재료)
data/docs/               메뉴 상세, 원두, 시즌 이벤트, 예약·단체 주문 규정, 공지사항 (RAG용)
eval/testset.csv         테스트 질문 30개와 채점 기준
eval/evaluate.py         채점 코드
prompts/                 수강생이 붙여 넣는 요청문: step0_setup(설치·실행·v0 평가) → step1_prompt → step2-1_faq → step2-2_tools → step2-3_rules → step3-1_search → step3-2_rag, 보조 util_run_app·util_evaluate
```

## 버전 만들기 규칙 (가장 중요)

- 새 단계는 앞 단계 파일을 고치지 말고 `chatbot/versions/`에 새 파일로 만든다. 앞 단계 파일을 복사해서 시작한다. 예: `v0_basic.py`를 복사해 `v1_prompt.py`
- 파일 이름은 `v숫자_이름.py` 형식이다.
- 버전 파일에는 `NAME`(화면에 보일 이름), `DESCRIPTION`(한 줄 설명), `build_graph()`가 있어야 한다. `build_graph()`는 컴파일된 LangGraph 그래프를 돌려준다.
- 파일 맨 위 설명(docstring)에 이 버전이 무엇을 바꿨는지와 그래프 모양을 적는다. 앱의 [구조] 탭에 그대로 보인다.
- 그래프 상태는 `chatbot/common.py`의 `ChatState`를 쓴다. 챗봇의 답은 `messages` 맨 끝에 `AIMessage`로 넣고, `route`에 답이 나온 경로를 적는다(예: "LLM", "규칙: FAQ", "LLM + 도구(calculate_order)"). RAG에서는 `sources`에 참고한 문서 파일 이름을 넣는다.
- LLM은 `get_llm()`, 임베딩은 `get_embeddings()`로만 만든다. 모델 이름은 `.env`에서 바꾼다.
- 가격·영업시간 같은 사실은 코드에 직접 적지 말고 `data/` 파일에서 읽는다.
- 벡터 저장소는 추가 설치가 필요 없는 `langchain_core.vectorstores.InMemoryVectorStore`를 쓴다.
- 새 패키지가 꼭 필요하면 `requirements.txt`에 추가하고 수강생에게 설치 명령을 알려 준다.

## 고치면 안 되는 것

- `eval/` 폴더 (`testset.csv`, `evaluate.py`): 모든 버전을 같은 기준으로 채점하기 위해서다.
- 앞 단계 버전 파일: 점수를 비교하려고 그대로 둔다.
- `.env` 파일: 안의 키를 화면에 출력하거나 코드에 적지 않는다.
- `app.py`, `chatbot/common.py`: 수강생이 직접 요청할 때만 고친다.

## 실행과 확인

- 앱 실행: 가상환경 파이썬 `-m streamlit run app.py --server.headless true --server.port 8501`을 백그라운드로 실행한다(Windows: PowerShell `Start-Process`, Mac: `nohup … &`). 대화가 서버 때문에 멈추지 않게 한다. 이미 켜져 있으면 수강생에게 사이드바의 [🔄 코드 다시 불러오기]를 누르라고 안내한다.
- 패키지 설치, 평가(OpenAI 호출), 서버 실행에는 인터넷과 명령 실행 허락이 필요하다. 필요하면 수강생에게 허락을 요청한다.
- 평가: 가상환경 파이썬 `-m eval.evaluate v1_prompt` (앱의 [평가] 탭에서도 할 수 있다)
- 코드를 고친 뒤에는 `python -c "from chatbot.versions.v1_prompt import build_graph; build_graph()"`처럼 불러오기가 되는지 먼저 확인한다.
- 파이썬 명령은 이 폴더의 가상환경 파이썬으로 실행한다: Windows `.venv\Scripts\python`, Mac `.venv/bin/python` (가상환경이 없으면 `python`). 실습 패키지는 가상환경에만 설치되어 있다.
