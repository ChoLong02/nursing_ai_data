"""v0 기본 챗봇: 시스템 프롬프트 한 줄과 LLM 한 번 호출이 전부다.

그래프: START → chatbot → END
"""

from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, StateGraph

from chatbot.common import ChatState, get_llm

NAME = "v0 기본"
DESCRIPTION = "시스템 프롬프트 한 줄만 있는 기본 챗봇"

SYSTEM_PROMPT = "당신은 모아카페의 챗봇입니다."


def build_graph():
    llm = get_llm()

    def chatbot(state: ChatState):
        messages = [SystemMessage(SYSTEM_PROMPT)] + state["messages"]
        answer = llm.invoke(messages)
        return {"messages": [answer], "route": "LLM"}

    graph = StateGraph(ChatState)
    graph.add_node("chatbot", chatbot)
    graph.add_edge(START, "chatbot")
    graph.add_edge("chatbot", END)
    return graph.compile()
