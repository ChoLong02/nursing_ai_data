"""실습 환경 점검.  실행: python check_env.py"""

import importlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ok = True


def check(label: str, passed: bool, hint: str = ""):
    global ok
    print(f"{'✅' if passed else '❌'} {label}")
    if not passed:
        ok = False
        if hint:
            print(f"   → {hint}")


check(f"Python 3.10 이상 (지금 {sys.version.split()[0]})", sys.version_info >= (3, 10),
      "python.org에서 Python 3.10 이상을 설치하세요.")

missing = []
for package in ["langchain", "langchain_openai", "langgraph", "langchain_text_splitters", "streamlit", "dotenv", "pandas"]:
    try:
        importlib.import_module(package)
    except ImportError:
        missing.append(package)
check("필요한 패키지 설치", not missing, f"빠진 패키지: {', '.join(missing)} → pip install -r requirements.txt")

env_file = ROOT / ".env"
check(".env 파일", env_file.exists(), ".env.example을 복사해 이름을 .env로 바꾸세요.")

if not missing:
    from dotenv import load_dotenv

    load_dotenv(env_file)
    key = os.getenv("OPENAI_API_KEY", "")
    check("OPENAI_API_KEY 입력", key.startswith("sk-") and "여기에" not in key,
          ".env 파일의 OPENAI_API_KEY= 뒤에 발급받은 키를 넣으세요.")

    if ok:
        sys.path.insert(0, str(ROOT))
        from chatbot.common import get_embeddings, get_llm, model_name

        try:
            reply = get_llm().invoke("'연결 성공'이라고만 답하세요.").content
            check(f"LLM 연결 ({model_name()}): {reply.strip()[:30]}", True)
        except Exception as e:
            check("LLM 연결", False, f"{type(e).__name__}: {e}")
        try:
            vector = get_embeddings().embed_query("모아카페")
            check(f"임베딩 연결 (벡터 길이 {len(vector)})", True)
        except Exception as e:
            check("임베딩 연결", False, f"{type(e).__name__}: {e}")

print("\n모두 통과했습니다. 'streamlit run app.py'로 앱을 실행하세요." if ok else "\n❌ 표시를 먼저 해결하세요.")
