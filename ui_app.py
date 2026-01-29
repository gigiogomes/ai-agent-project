import os
import streamlit as st
from typing import Dict, Any, List
from agent import ReasoningAgent, AgentReply

APP_TITLE = "Reasoning Agent • Chat UI Demo"

def init_state():
    if "agent" not in st.session_state:
        st.session_state.agent = ReasoningAgent()
    if "messages" not in st.session_state:
        st.session_state.messages = [] # [{'role': 'user'|'assistant', 'content': str, 'trace': [ToolEvent]?}]

def sidebar():
    st.sidebar.title("Controls")

    # Show whether OpenAI small-talk is enabled
    st.sidebar.caption(
        "Small-talk: " + ("OpenAI enabled" if os.getenv("OPENAI_API_KEY") else "local replies")
    )

    st.sidebar.caption("Adjust UI behavior (no external APIs for tools).")
    st.sidebar.divider()
    st.sidebar.checkbox("Show tool trace", value=True, key="show_trace")
    if st.sidebar.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

def render_header():
    st.markdown(
        f"""
        <div style="padding:1rem;border-radius:16px;background:linear-gradient(90deg,#f7f7ff,#f1f5ff);">
          <h2 style="margin:0;">{APP_TITLE}</h2>
          <p style="margin:0.25rem 0 0;color:#444;">
             Chat with a small reasoning agent that routes to tools and remembers the session.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_history():
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("trace") and st.session_state.get("show_trace"):
                with st.expander("Run trace", expanded=False):
                    for i, ev in enumerate(m["trace"], start=1):
                        st.markdown(
                            f"- **{i}. Tool:** `{ev.name}`  \n"
                            f"  **Input:** `{ev.input}`  \n"
                            f"  **OK:** `{ev.ok}`  \n"
                            f"  **Output:** `{ev.output}`"
                        )

def main():
    st.set_page_config(page_icon=APP_TITLE, layout="wide")
    init_state()
    sidebar()
    render_header()
    st.divider()
    render_history()

    user = st.chat_input("Type a message (e.g., 12*(3+4), time, remember x=y, 'explain this in brief')...")
    if user:
        st.session_state.messages.append({"role": "user", "content": user})
        with st.chat_message("assistant"):
            # PASS HISTORY so the agent can use previous turns
            reply: AgentReply = st.session_state.agent.chat(
                user,
                history=st.session_state.messages
            )
            st.markdown(reply.text)
            trace = reply.tool_events
            if trace and st.session_state.get("show_trace"):
                with st.expander("Run trace", expanded=False):
                    for i, ev in enumerate(trace, start=1):
                        st.markdown(
                            f"- **{i}. Tool:** `{ev.name}`  \n"
                            f"  **Input:** `{ev.input}`  \n"
                            f"  **OK:** `{ev.ok}`  \n"
                            f"  **Output:** {ev.output}`"
                        )
            st.session_state.messages.append(
                {"role": "assistant", "content": reply.text, "trace": trace}
            )
            st.rerun()

if __name__ ==  "__main__":
    main()