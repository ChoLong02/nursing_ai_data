# 모아카페 QnA 챗봇 실습

가상의 카페 '모아카페'의 손님 질문에 답하는 챗봇입니다. 기본 챗봇에서 시작해 AI 코딩 도우미에게 말로 요청하며 기법을 하나씩 더합니다. 단계마다 테스트 질문 30개로 답변 품질 점수를 확인합니다.

※ 모아카페와 그 메뉴·가격·주소·전화번호는 실습용으로 지어낸 것입니다.

## 목차

1. [실습 흐름](#1-실습-흐름)
2. [준비물](#2-준비물)
3. [설치와 실행 (Codex에게 맡기기)](#3-설치와-실행-codex에게-맡기기)
4. [Codex 없이 직접 할 때 (참고)](#4-codex-없이-직접-할-때-참고)
5. [화면 사용법](#5-화면-사용법)
6. [실습 단계와 프롬프트](#6-실습-단계와-프롬프트)
7. [폴더 구성](#7-폴더-구성)
8. [막혔을 때](#8-막혔을-때)

## 1. 실습 흐름

모든 작업은 VS Code의 **Codex**에게 시킵니다. 직접 명령을 입력하거나 코드를 짜지 않습니다.

1. `step0_basic` 폴더(기본 코드 v0)를 VS Code로 열고, `.env` 파일에 내 OpenAI 키를 넣습니다.
2. `prompts/step0_setup.md`를 Codex에 붙여 넣으면 Codex가 설치, 점검, 앱 서버 실행, v0 평가를 합니다.
3. `prompts/`의 단계별 프롬프트를 차례로 붙여 넣어 v1 → v2 → v3를 만듭니다. 단계가 끝날 때마다 Codex가 새 버전을 평가해 점수를 보여 줍니다.

| 단계 | 더해지는 기법 | 프롬프트 |
|---|---|---|
| 0 준비 | 설치, 앱 실행, v0 평가 | `step0_setup.md` |
| v1 프롬프트 | 프롬프트 엔지니어링 | `step1_prompt.md` |
| v2 규칙 기반 | 안전 규칙, 예상 질문과 답(FAQ), 계산·추천은 코드로 | `step2-1_faq.md`, `step2-2_tools.md`, `step2-3_rules.md` |
| v3 RAG | 문서 검색 | `step3-1_search.md`, `step3-2_rag.md` |

중간에 따라가지 못하면 강사가 나눠 주는 단계별 완성 코드로 이어 할 수 있습니다. 옮길 때는 쓰던 폴더의 `.env` 파일을 새 폴더에 복사해 넣으세요.

## 2. 준비물

- **Python 3.12 권장 (3.10~3.13)**: [python.org](https://www.python.org/downloads/)에서 설치합니다. 가장 새로 나온 버전은 실습 패키지가 아직 지원하지 않을 수 있습니다. Windows는 설치 첫 화면에서 **Add python.exe to PATH**를 꼭 체크하세요.
- **OpenAI API 키**: [platform.openai.com](https://platform.openai.com/api-keys)에서 발급합니다.
- **AI 코딩 도우미 Codex**: VS Code에 Codex 확장(확장 ID: openai.chatgpt)을 설치하고 ChatGPT 계정이나 API 키로 로그인합니다. 다른 도우미(Claude Code, Gemini CLI 등)를 써도 됩니다. 폴더마다 있는 `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`에 도우미가 읽을 안내가 들어 있습니다.

## 3. 설치와 실행 (Codex에게 맡기기)

1. VS Code에서 파일 → 폴더 열기로 `step0_basic` 폴더를 엽니다.
2. `.env` 파일을 열어 `OPENAI_API_KEY=` 바로 뒤에 발급받은 키를 붙여 넣고 저장합니다. 키 앞뒤에 빈칸이나 따옴표가 없어야 합니다. (`.env`가 없으면 `.env.example`을 복사해 이름을 `.env`로 바꿉니다.)
3. Codex 창에 `prompts/step0_setup.md`의 내용 전체를 붙여 넣고 보냅니다.
4. Codex가 **명령 실행이나 인터넷 사용을 허락해 달라고 하면, 내용을 확인하고 허용**합니다. 패키지 설치, 앱 서버 실행, 평가(OpenAI 호출)에 필요합니다.
5. Codex가 알려 준 주소(보통 http://localhost:8501)를 브라우저로 엽니다. 왼쪽 위에 실행 중인 폴더 이름이 보입니다.

> `.env` 파일에는 내 키가 들어 있습니다. 다른 사람에게 보내거나 인터넷에 올리지 마세요.

앱이 꺼졌거나 이상하면 `prompts/util_run_app.md`를 Codex에 붙여 넣어 다시 켭니다.

## 4. Codex 없이 직접 할 때 (참고)

터미널에서 이 폴더로 이동해 입력합니다. 가상환경을 켜지 않고 경로로 실행하는 방법입니다.

| | Windows | Mac |
|---|---|---|
| 가상환경 만들기 | `python -m venv .venv` | `python3 -m venv .venv` |
| 패키지 설치 | `.venv\Scripts\python -m pip install -r requirements.txt` | `.venv/bin/python -m pip install -r requirements.txt` |
| 점검 | `.venv\Scripts\python check_env.py` | `.venv/bin/python check_env.py` |
| 앱 실행 | `.venv\Scripts\python -m streamlit run app.py` | `.venv/bin/python -m streamlit run app.py` |
| 평가 | `.venv\Scripts\python -m eval.evaluate v0_basic` | `.venv/bin/python -m eval.evaluate v0_basic` |

앱을 끌 때는 터미널에서 `Ctrl + C`를 누릅니다.

## 5. 화면 사용법

| 탭 | 하는 일 |
|---|---|
| 💬 채팅 | 왼쪽에서 버전을 고르고 대화합니다. 답 아래에 답이 나온 **경로**(LLM, 규칙: FAQ, 도구 이름)와 **참고 문서**가 보입니다 |
| 🔍 비교 | 같은 질문을 모든 버전에 물어 답을 나란히 봅니다 |
| 📊 평가 | 테스트 질문 30개로 채점합니다. **정답** / **모름**(모른다고 답함, 지어내지 않음) / **오답**(틀린 정보를 사실처럼 말함 = 환각)으로 나눠 보여 줍니다 |
| 🧭 구조 | 고른 버전의 LangGraph 그래프 그림입니다. 단계가 올라갈수록 그래프가 어떻게 바뀌는지 봅니다 |

## 6. 실습 단계와 프롬프트

`prompts/README.md`에 순서와 쓰는 법이 있습니다. 요약하면 이렇습니다.

1. `prompts/` 폴더의 파일을 순서대로 열어 **내용 전체를 복사**해 Codex에 붙여 넣습니다. 한 번에 파일 하나씩 보냅니다.
2. 각 단계의 마지막 프롬프트(`step1_prompt.md`, `step2-3_rules.md`, `step3-2_rag.md`)가 끝나면 Codex가 새 버전을 평가해 점수와 틀린 문항을 보여 줍니다. 앱에서 **🔄 코드 다시 불러오기**를 누르면 채팅·비교·평가 탭에서도 확인할 수 있습니다.
3. `step2-1_faq.md`가 끝나면 Codex가 보여 주는 FAQ 표를 `data/staff_notes.md`와 비교해 직접 검수합니다.
4. 모든 버전을 다시 평가해 비교하려면 `prompts/util_evaluate.md`를 붙여 넣습니다.

프롬프트에는 파일 이름, 시스템 프롬프트 문구, 규칙, 도구 동작, 검색 설정까지 정해 두어서 모두가 거의 같은 코드를 얻습니다. 단계마다 **틀린 문항 하나를 골라 왜 틀렸는지** 살펴보면 기법의 효과와 한계가 잘 보입니다.

## 7. 폴더 구성

`step3_rag` 기준입니다. 앞 단계 폴더에는 그 단계까지의 파일만 있습니다.

```
step3_rag/
├─ app.py                 웹 화면
├─ check_env.py           설치·키·연결 점검
├─ requirements.txt       필요한 패키지 목록
├─ .env                   API 키를 넣는 파일 (값이 비어 있음)
├─ .env.example           .env와 같은 내용의 예시
├─ AGENTS.md              AI 코딩 도우미용 안내 (CLAUDE.md, GEMINI.md도 내용이 같음)
├─ prompts/               Codex 프롬프트: 0단계 설치·실행, 단계별 6개, 보조 2개, 사용법(README.md)
├─ chatbot/
│  ├─ common.py           LLM 연결, 데이터 읽기, 대화 상태
│  ├─ cafe_tools.py       (step2부터) 가격 계산·영업 확인·배달·스탬프·메뉴 추천 도구
│  ├─ cafe_rag.py         (step3) 문서 조각내기·임베딩·검색
│  └─ versions/           단계별 챗봇 (v*.py 파일을 앱이 자동으로 찾음)
│     ├─ v0_basic.py
│     ├─ v1_prompt.py     (step1부터)
│     ├─ v2_rules.py      (step2부터)
│     └─ v3_rag.py        (step3)
├─ data/
│  ├─ basic_info.md       매장 기본 정보, 메뉴와 가격
│  ├─ staff_notes.md      직원 응대 메모 (FAQ 재료)
│  ├─ faq.json            (step2부터) 검수한 예상 질문과 답
│  ├─ menu.json           메뉴별 가격·카페인·단맛·우유·비건·인기·배달 여부
│  ├─ store_rules.json    영업시간, 옵션 가격, 텀블러 할인, 배달·스탬프 규칙
│  └─ docs/               메뉴 상세, 원두, 시즌 이벤트, 예약·단체 주문, 원산지, 공지사항 (RAG용)
└─ eval/
   ├─ testset.csv         테스트 질문 30개와 채점 기준 (고치지 않음)
   ├─ evaluate.py         채점 코드 (고치지 않음)
   └─ results/            버전별 평가 결과가 저장되는 곳
```

평가는 명령으로도 돌릴 수 있습니다: `python -m eval.evaluate v1_prompt`

## 8. 막혔을 때

| 증상 | 해결 |
|---|---|
| `python`을 찾을 수 없다고 나옴 | Windows: Python을 다시 설치하며 **Add python.exe to PATH** 체크. Mac: `python3`로 입력 |
| `pip install`이 실패함 | 가상환경을 켰는지 확인(`.venv\Scripts\activate`), 인터넷 연결 확인 후 다시 실행 |
| Windows에서 activate가 막힘(실행 정책 오류) | PowerShell 대신 명령 프롬프트(cmd)에서 실행 |
| `AuthenticationError` / 401 | `.env`의 키가 맞는지, 앞뒤에 빈칸이나 따옴표가 없는지 확인. 폴더를 옮겼다면 `.env`를 복사했는지 확인 |
| `RateLimitError` / 429 | 잠시 뒤 다시 실행. 계속되면 OpenAI 계정의 결제·사용 한도 확인 |
| 코드를 고쳤는데 화면이 그대로임 | 사이드바의 **🔄 코드 다시 불러오기** |
| 새 버전이 목록에 안 보임 | 파일이 `chatbot/versions/` 안에 있고 이름이 `v숫자_이름.py`인지 확인 |
| 버전 파일 오류로 앱이 멈춤 | 오류 메시지를 그대로 복사해 코딩 도우미에게 "이 오류를 고쳐 줘"라고 요청 |
| 단계를 따라가지 못함 | 강사가 나눠 주는 단계별 완성 코드로 옮겨 가서 이어 하기. `.env`를 복사해 넣기 |
