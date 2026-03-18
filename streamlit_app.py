import os
import asyncio
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
import plotly.graph_objects as go

# ======================================================
# Page config
# ======================================================
st.set_page_config(
    page_title="MCP Agent Chatbot",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 MCP Agent Chatbot")
st.caption("Agent-driven • MCP tools • Search • Vector • Graphs")

# ======================================================
# Check Groq key
# ======================================================
if not os.getenv("GROQ_API_KEY"):
    st.error("❌ GROQ_API_KEY missing in .env")
    st.stop()

# ======================================================
# Session state
# ======================================================
if "agent" not in st.session_state:
    st.session_state.agent = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "uploaded_dataframe" not in st.session_state:
    st.session_state.uploaded_dataframe = None

# ======================================================
# Sidebar – ChatGPT-style (+) file upload
# ======================================================
with st.sidebar:
    st.markdown("## 📎 Attach file")
    uploaded_file = st.file_uploader(
        "",
        type=["csv", "xlsx"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.session_state.uploaded_dataframe = df
            st.success(f"Attached: {uploaded_file.name}")
            st.caption(f"Columns: {', '.join(df.columns)}")
        except Exception as e:
            st.error("Failed to read file")
            st.exception(e)

# ======================================================
# Create agent safely
# ======================================================
async def create_agent():
    client = MultiServerMCPClient(
        {
            "vector": {
                "transport": "stdio",
                "command": "python",
                "args": ["mcp_servers/vector_server.py"],
                "cwd": ".",
            },
            "search": {
                "transport": "stdio",
                "command": "python",
                "args": ["mcp_servers/duckduckgo_search_server.py"],
                "cwd": ".",
            },
            "graph": {
                "transport": "stdio",
                "command": "python",
                "args": ["mcp_servers/graph_server.py"],
                "cwd": ".",
            },
            
            "weather": {
                "transport": "streamable-http",
                "url": "http://localhost:8000/mcp",
            },
             "duckcreek": {
            "transport": "streamable-http",
            "url": "http://localhost:9000/mcp",  # Duck Creek MCP server
        },
        }
    )

    try:
        tools = await client.get_tools()
    except Exception as e:
        st.error("❌ Failed to start one or more MCP servers")
        st.exception(e)
        st.stop()

    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        temperature=0,
    )

    agent = create_react_agent(
        model=llm,
        tools=tools,
    )

    return agent

# ======================================================
# Initialize agent once
# ======================================================
if st.session_state.agent is None:
    with st.spinner("🚀 Starting MCP agent..."):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        st.session_state.agent = loop.run_until_complete(create_agent())

# ======================================================
# Helpers
# ======================================================
def extract_tools_used(result):
    tools = []
    for msg in result.get("messages", []):
        if hasattr(msg, "type") and msg.type == "tool":
            if msg.name not in tools:
                tools.append(msg.name)
    return tools

def extract_final_output(result):
    for msg in reversed(result.get("messages", [])):
        if hasattr(msg, "type") and msg.type == "ai" and msg.content:
            return msg.content
        if hasattr(msg, "type") and msg.type == "tool":
            return msg.content
    return None

# ======================================================
# Render chat history
# ======================================================
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ======================================================
# Chat input
# ======================================================
user_input = st.chat_input("Ask a question…")

if user_input:
    st.session_state.chat_history.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):

            async def run_agent():
                payload = {
                    "messages": [
                         {
                              "role": "system",
                              "content": (
                              "You are an assistant using tools. "
                              "When a tool returns data, use that data directly in your final answer. "
                             " Do NOT invent or assume any tools. "
                               "For weather-related questions, you MUST use the `get_weather` tool. "
                               "If a tool is not available, answer using the available tools only."
                             
                                )
                            },
                        {"role": "user", "content": user_input}
                    ]
                }

                # Pass data (NOT file path) if uploaded
                if st.session_state.uploaded_dataframe is not None:
                    payload["data"] = st.session_state.uploaded_dataframe.to_dict(
                        orient="list"
                    )

                return await st.session_state.agent.ainvoke(payload)

            result = asyncio.run(run_agent())

            output = extract_final_output(result)
            tools_used = extract_tools_used(result)

            # ==================================================
            # Render graph if Plotly JSON returned
            # ==================================================
            if isinstance(output, dict):
                fig = go.Figure(output)
                st.plotly_chart(fig, use_container_width=True)
            elif isinstance(output, str):
                if output.startswith("http") and "quickchart.io" in output:
                    st.image(output, caption="📊 Generated Chart", use_container_width=True)
                else:
                    st.markdown(output)
            else:
                st.markdown("No output generated.")

            # Tools used
            if tools_used:
                st.markdown(
                    f"<small><b>Tools used:</b> "
                    f"{', '.join('🔧 ' + t for t in tools_used)}</small>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<small><b>Tools used:</b> 🤖 LLM only</small>",
                    unsafe_allow_html=True,
                )

    st.session_state.chat_history.append(
        {"role": "assistant", "content": str(output)}
    )
