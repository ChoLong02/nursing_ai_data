"""모든 버전이 함께 쓰는 것: LLM 연결, 데이터 읽기, 대화 상태(ChatState)."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langgraph.graph import MessagesState

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

# .env 파일의 OPENAI_API_KEY, OPENAI_MODEL 등을 읽어 온다
load_dotenv(ROOT / ".env")

DEFAULT_MODEL = "gpt-4.1-mini"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"


def model_name() -> str:
    return os.getenv("OPENAI_MODEL") or DEFAULT_MODEL


def get_llm(temperature: float = 0) -> ChatOpenAI:
    """챗봇이 쓰는 LLM. 모델은 .env의 OPENAI_MODEL로 바꾼다."""
    return ChatOpenAI(model=model_name(), temperature=temperature, max_retries=5, timeout=60)


def get_judge_llm() -> ChatOpenAI:
    """평가(채점)에 쓰는 LLM. .env의 OPENAI_JUDGE_MODEL이 없으면 챗봇과 같은 모델을 쓴다."""
    judge_model = os.getenv("OPENAI_JUDGE_MODEL") or model_name()
    return ChatOpenAI(model=judge_model, temperature=0, max_retries=5, timeout=60)


def get_embeddings() -> OpenAIEmbeddings:
    """RAG에서 문서를 숫자 벡터로 바꿀 때 쓰는 임베딩 모델."""
    return OpenAIEmbeddings(model=os.getenv("OPENAI_EMBEDDING_MODEL") or DEFAULT_EMBEDDING_MODEL)


def read_text(name: str) -> str:
    """data 폴더의 글 파일을 읽는다. 예: read_text("basic_info.md")"""
    return (DATA_DIR / name).read_text(encoding="utf-8")


def read_json(name: str):
    """data 폴더의 JSON 파일을 읽는다. 예: read_json("menu.json")"""
    return json.loads(read_text(name))


class ChatState(MessagesState):
    """그래프가 주고받는 대화 상태.

    messages: 대화 내용 (MessagesState에 들어 있음). 챗봇의 답은 맨 끝에 AIMessage로 넣는다.
    route:    답이 어느 경로로 나왔는지 화면에 보여 줄 짧은 설명. 예: "LLM", "규칙: FAQ"
    context:  RAG 단계에서 찾은 문서 내용
    sources:  RAG 단계에서 참고한 문서 파일 이름 목록
    """

    route: str
    context: str
    sources: list[str]
