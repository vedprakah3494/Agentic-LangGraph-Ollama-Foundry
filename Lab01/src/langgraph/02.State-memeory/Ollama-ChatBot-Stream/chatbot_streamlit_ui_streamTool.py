import uuid
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import ( HumanMessage, AIMessage, ToolMessage)
from langchain_core.runnables import RunnableConfig
from chatbot_streamlit_streamTool import (
    graph,
    retriveAll_threads
)

load_dotenv()

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="LangGraph Multi Session Chatbot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 LangGraph Multi Session Chatbot")

# --------------------------------------------------
# Session Initialization
# --------------------------------------------------

if "sessions" not in st.session_state:
    threads = retriveAll_threads()
    if not threads:
        threads = ["Chat 1"]
    st.session_state.sessions = threads

if "active_chat" not in st.session_state:
    st.session_state.active_chat = st.session_state.sessions[-1]

if "stopped" not in st.session_state:
    st.session_state.stopped = False

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.title("Chats")
    if st.button("➕ New Chat"):
        chat_name = f"Chat-{uuid.uuid4().hex[:6]}"
        st.session_state.sessions.append(
            chat_name
        )
        st.session_state.active_chat = chat_name
        st.session_state.stopped = False
        st.rerun()
    st.markdown("---")
    st.subheader("Conversations")

    for idx, thread in enumerate(
        st.session_state.sessions
    ):
        if st.button(
            thread,
            key=f"thread_{idx}"
        ):
            st.session_state.active_chat = thread
            st.session_state.stopped = False
            st.rerun()

# --------------------------------------------------
# Current Chat
# --------------------------------------------------

st.subheader(
    f"Current Chat: {st.session_state.active_chat}"
)

# --------------------------------------------------
# LangGraph Config
# --------------------------------------------------

settings: RunnableConfig = {
    "configurable": {
        "thread_id":
        st.session_state.active_chat
    }
}

# --------------------------------------------------
# Load State
# --------------------------------------------------

messages = []
try:
    saved_state = graph.get_state(
        config=settings
    )
    if saved_state and saved_state.values:
        messages = saved_state.values.get(
            "messages",
            []
        )
except Exception as ex:

    st.error(
        f"Unable to load chat history: {ex}"
    )

# --------------------------------------------------
# Display Existing Messages
# --------------------------------------------------

for msg in messages:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(msg.content)
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
         st.markdown(msg.content)

# --------------------------------------------------
# User Input
# --------------------------------------------------

user_message = st.chat_input(
    "Ask anything...",
    disabled=st.session_state.stopped
)

# --------------------------------------------------
# Process Message
# --------------------------------------------------

if user_message:
    with st.chat_message("user"):
        st.markdown(user_message)

    if user_message.lower().strip() in [
        "bye",
        "quit",
        "exit"
    ]:
        st.session_state.stopped = True
        with st.chat_message("assistant"):
            st.markdown("👋 Goodbye!")
    else:
        status = st.status(
            "Thinking...",
            expanded=True
        )
        with st.chat_message("assistant"):
            placeholder = st.empty()
            final_response = ""
            try:
                for event in graph.stream(
                    {
                        "messages": [
                            HumanMessage(
                                content=user_message
                            )
                        ]
                    },
                    config=settings,
                    stream_mode="updates"
                ):

                    #DEBUG
                    # st.write(event)

                    if "chatbot" in event:
                        output = event["chatbot"]
                        if "messages" in output:
                            last_message = output["messages"][-1]
                            if isinstance(
                                last_message,
                                AIMessage
                            ):
                                if last_message.content:
                                    final_response = (
                                        last_message.content
                                    )
                                    placeholder.markdown(
                                        final_response
                                    )

            except Exception as ex:
                st.error(
                    f"Error generating response: {ex}"
                )

    st.rerun()


    