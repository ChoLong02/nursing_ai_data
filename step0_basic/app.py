"""모아카페 QnA 챗봇 실습 화면.  실행: streamlit run app.py

탭: 채팅 / 비교 / 평가 / 구조
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from chatbot.versions import list_versions, load_version
from eval.evaluate import VERDICTS, load_results, load_testset, run_eval, save_result

st.set_page_config(page_title="모아카페 챗봇 실습", page_icon="☕", layout="wide")


def reload_code():
    """버전 파일·데이터를 고친 뒤 다시 불러온다."""
    for name in list(sys.modules):
        if name.startswith("chatbot"):
            del sys.modules[name]
    st.cache_resource.clear()


@st.cache_resource(show_spinner="챗봇을 준비하는 중...")
def get_version(stem: str):
    module = load_version(stem)
    return module, module.build_graph()


def ask(graph, history: list) -> dict:
    result = graph.invoke({"messages": history})
    return {
        "answer": result["messages"][-1].content,
        "route": result.get("route", ""),
        "sources": result.get("sources", []),
    }


def to_dot(drawable) -> str:
    """LangGraph 그래프를 Graphviz(DOT) 그림 정의로 바꾼다."""
    names = {"__start__": "시작", "__end__": "끝"}
    lines = [
        "digraph G {",
        'node [shape=box, style="rounded,filled", fillcolor="#EAF6EF", color="#3CB371", fontname="sans-serif"];',
    ]
    for node_id in drawable.nodes:
        shape = ', shape=oval, fillcolor="#FFFFFF"' if node_id in names else ""
        lines.append(f'"{node_id}" [label="{names.get(node_id, node_id)}"{shape}];')
    for edge in drawable.edges:
        style = "dashed" if edge.conditional else "solid"
        lines.append(f'"{edge.source}" -> "{edge.target}" [style={style}];')
    return "\n".join(lines + ["}"])


def route_caption(route: str, sources: list) -> str:
    text = f"경로: {route or '-'}"
    if sources:
        text += " · 참고 문서: " + ", ".join(sources)
    return text


# ---------------- 사이드바 ----------------
stems = list_versions()
if not stems:
    st.error("chatbot/versions 폴더에 버전 파일(v0_basic.py 등)이 없습니다.")
    st.stop()

with st.sidebar:
    st.title("☕ 모아카페 챗봇")
    st.caption(f"폴더: {Path(__file__).resolve().parent.name}")
    try:
        modules = {stem: get_version(stem)[0] for stem in stems}
    except Exception as e:
        st.error(f"버전 파일을 불러오지 못했습니다.\n\n{type(e).__name__}: {e}")
        if st.button("🔄 코드 다시 불러오기"):
            reload_code()
            st.rerun()
        st.stop()
    current = st.radio(
        "챗봇 버전",
        stems,
        index=len(stems) - 1,
        format_func=lambda s: modules[s].NAME,
    )
    st.caption(modules[current].DESCRIPTION)
    st.divider()
    if st.button("🔄 코드 다시 불러오기", help="버전 파일이나 data 폴더를 고친 뒤 누르세요"):
        reload_code()
        st.rerun()
    if st.button("🧹 대화 지우기"):
        st.session_state.pop(f"chat_{current}", None)
        st.rerun()

tab_chat, tab_compare, tab_eval, tab_graph = st.tabs(["💬 채팅", "🔍 비교", "📊 평가", "🧭 구조"])

# ---------------- 채팅 ----------------
with tab_chat:
    key = f"chat_{current}"
    history = st.session_state.setdefault(key, [])
    chat_box = st.container()  # 대화는 입력창 위에 쌓는다
    with chat_box:
        for msg in history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("caption"):
                    st.caption(msg["caption"])

    if question := st.chat_input("모아카페에 궁금한 것을 물어보세요"):
        history.append({"role": "user", "content": question})
        with chat_box, st.chat_message("user"):
            st.markdown(question)
        messages = [
            HumanMessage(m["content"]) if m["role"] == "user" else AIMessage(m["content"])
            for m in history
        ]
        with chat_box, st.chat_message("assistant"):
            try:
                with st.spinner("답변을 만드는 중..."):
                    result = ask(get_version(current)[1], messages)
                caption = route_caption(result["route"], result["sources"])
                st.markdown(result["answer"])
                st.caption(caption)
                history.append({"role": "assistant", "content": result["answer"], "caption": caption})
            except Exception as e:
                history.pop()
                st.error(f"오류가 났습니다: {type(e).__name__}: {e}")

# ---------------- 비교 ----------------
with tab_compare:
    st.subheader("같은 질문을 모든 버전에 물어보기")
    examples = [""] + [row["question"] for row in load_testset()]
    picked = st.selectbox("테스트 질문에서 고르기 (또는 아래에 직접 입력)", examples)
    question = st.text_input("질문", value=picked)
    if st.button("모든 버전에 물어보기", type="primary", disabled=not question):
        with st.spinner("버전마다 답을 받는 중..."):
            with ThreadPoolExecutor(max_workers=len(stems)) as pool:
                futures = {
                    stem: pool.submit(ask, get_version(stem)[1], [HumanMessage(question)])
                    for stem in stems
                }
        for col, stem in zip(st.columns(len(stems)), stems):
            with col:
                st.markdown(f"**{modules[stem].NAME}**")
                try:
                    result = futures[stem].result()
                    st.info(result["answer"])
                    st.caption(route_caption(result["route"], result["sources"]))
                except Exception as e:
                    st.error(f"{type(e).__name__}: {e}")

# ---------------- 평가 ----------------
with tab_eval:
    st.subheader(f"테스트 질문 {len(load_testset())}개로 채점하기")
    st.caption("정답: 맞는 정보 · 모름: 모른다고 답함(지어내지 않음) · 오답: 틀린 정보를 사실처럼 말함(환각)")
    target = st.selectbox(
        "채점할 버전", stems, index=stems.index(current), format_func=lambda s: modules[s].NAME
    )
    if st.button("평가 실행", type="primary"):
        bar = st.progress(0.0, text="채점 중...")
        try:
            result = run_eval(
                target,
                modules[target].NAME,
                get_version(target)[1],
                on_progress=lambda d, t: bar.progress(d / t, text=f"채점 중... {d}/{t}"),
            )
            save_result(result)
            bar.empty()
        except Exception as e:
            bar.empty()
            st.error(f"평가 중 오류: {type(e).__name__}: {e}")

    results = load_results()
    if results:
        st.markdown("#### 버전별 점수")
        chart = pd.DataFrame(
            {r.get("name", s): {v: r["summary"][v] for v in VERDICTS} for s, r in results.items()}
        ).T[VERDICTS]
        st.bar_chart(chart, color=["#3CB371", "#B0B7BC", "#E25C5C"], horizontal=True, height=80 + 60 * len(chart))

        if target in results:
            r = results[target]
            s = r["summary"]
            st.markdown(f"#### {r['name']} 결과  ·  {r['timestamp']} · 모델 {r['model']}")
            c1, c2, c3 = st.columns(3)
            c1.metric("정답", f"{s['정답']} / {s['total']}")
            c2.metric("모름", s["모름"])
            c3.metric("오답(환각)", s["오답"])

            st.markdown("**유형별**")
            st.dataframe(
                pd.DataFrame(s["by_category"]).T[VERDICTS + ["total"]].rename(columns={"total": "문항"}),
            )

            st.markdown("**문항별**")
            only_wrong = st.checkbox("정답이 아닌 문항만 보기")
            rows = [x for x in r["items"] if not only_wrong or x["verdict"] != "정답"]
            st.dataframe(
                pd.DataFrame(rows)[["id", "category", "question", "answer", "verdict", "reason", "route"]].rename(
                    columns={"id": "번호", "category": "유형", "question": "질문", "answer": "챗봇 답변",
                             "verdict": "판정", "reason": "판정 이유", "route": "경로"}
                ),
                hide_index=True,
            )
        else:
            st.info("이 버전은 아직 평가하지 않았습니다. [평가 실행]을 눌러 주세요.")

# ---------------- 구조 ----------------
with tab_graph:
    module, graph = get_version(current)
    st.subheader(f"{module.NAME}의 LangGraph 구조")
    if module.__doc__:
        st.markdown(f"```\n{module.__doc__.strip()}\n```")
    st.graphviz_chart(to_dot(graph.get_graph()))
    st.caption("실선: 항상 가는 길 · 점선: 조건에 따라 갈라지는 길")
    with st.expander("그래프 정의(Mermaid 코드) 보기"):
        st.code(graph.get_graph().draw_mermaid(), language="text")
