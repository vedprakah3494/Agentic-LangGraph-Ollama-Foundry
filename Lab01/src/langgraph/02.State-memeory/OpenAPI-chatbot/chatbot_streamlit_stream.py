
import os
import sqlite3

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from typing import TypedDict
from langchain_core.runnables import RunnableConfig

load_dotenv()

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_MODEL"],
    base_url=f"{endpoint}/openai/v1/",
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)


class ChatState(TypedDict, total=False):
    user_message: str
    chat_history: list[dict]
    reply: str


def chatbot(state):
    history = state.get("chat_history", [])
    history.append({
        "role": "user",
        "content": state["user_message"]
    })
    reply = ""
    for chunk in llm.stream(history):
        reply += chunk.content

        yield {
            "reply": reply
        }
    history.append({
        "role": "assistant",
        "content": reply
    })
    yield {
        "chat_history": history,
        "reply": reply
    }

settings: RunnableConfig = {
    "configurable": {
        "thread_id": "test3"
    }
}
graph_builder = StateGraph(ChatState)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# Same db file as chatbot_memory.py -> both programs share saved history.
# Use check_same_thread=False to allow access from multiple threads
connection = sqlite3.connect("chatbot_memory.db", check_same_thread=False) 
checkpointer = SqliteSaver(connection)
graph = graph_builder.compile(checkpointer=checkpointer)

def retriveAll_threads():
    all_thread=set()
    for checkpoint in checkpointer.list(None):
        all_thread.add(checkpoint.config['configurable']['thread_id'])
    return list(all_thread)

# for event in graph.stream(
#     {"user_message": "test"},
#     config=settings,
#     stream_mode="updates"
# ):
#      if "chatbot" in event:
#             output = event["chatbot"]
#             if "reply" in output:
#                 current_reply = output["reply"]
#                 print(current_reply)
                  
    