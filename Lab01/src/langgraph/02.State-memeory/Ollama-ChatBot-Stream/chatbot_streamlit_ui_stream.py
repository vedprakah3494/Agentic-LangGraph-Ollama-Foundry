import uuid

import streamlit as st
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

from chatbot_streamlit_stream import graph, retriveAll_threads

load_dotenv()

# --------------------------------------------------
# Page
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

st.sidebar.title("Chats")

if st.sidebar.button("➕ New Chat"):
    chat_name = f"Chat-{uuid.uuid4().hex[:6]}"
    st.session_state.sessions.append(chat_name)
    st.session_state.active_chat = chat_name
    st.session_state.stopped = False
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Conversations")

for idx, thread in enumerate(st.session_state.sessions):

    if st.sidebar.button(
        thread,
        key=f"thread_btn_{idx}"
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
        "thread_id": st.session_state.active_chat
    }
}

# --------------------------------------------------
# Load Conversation
# --------------------------------------------------

chat_history = []

try:

    saved_state = graph.get_state(
        config=settings
    )

    if saved_state and saved_state.values:

        chat_history = saved_state.values.get(
            "chat_history",
            []
        )

except Exception as ex:

    st.error(
        f"Unable to load conversation: {ex}"
    )

# --------------------------------------------------
# Display Chat History
# --------------------------------------------------

for msg in chat_history:

    role = msg.get("role", "assistant")
    content = msg.get("content", "")

    with st.chat_message(role):
        st.markdown(content)

# --------------------------------------------------
# Chat Input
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

    # Exit Chat

    if user_message.strip().lower() in [
        "bye",
        "quit",
        "exit"
    ]:

        st.session_state.stopped = True

        with st.chat_message("assistant"):
            st.markdown("👋 Goodbye!")

    else:

        with st.chat_message("assistant"):

            placeholder = st.empty()

            current_reply = ""

            try:

                for event in graph.stream(
                    {
                        "user_message": user_message
                    },
                    config=settings,
                    stream_mode="updates"
                ):

                    if "chatbot" in event:

                        output = event["chatbot"]

                        if "reply" in output:

                            current_reply = output["reply"]

                            placeholder.markdown(
                                current_reply
                            )

            except Exception as ex:

                st.error(
                    f"Error generating response: {ex}"
                )
    
    st.rerun()