import sqlite3
import requests

from typing import Annotated
from typing_extensions import TypedDict

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage

from langchain_community.tools import DuckDuckGoSearchRun

from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.runnables import RunnableConfig

# =====================================================
# State
# =====================================================

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]


# =====================================================
# LLM
# =====================================================

llm = ChatOllama(
    model="gpt-oss:120b-cloud",
    temperature=0
)

# =====================================================
# Tools
# =====================================================

search_tool = DuckDuckGoSearchRun()


@tool
def calculator(
    first_num: float,
    second_num: float,
    operation: str
) -> dict:
    """
    Perform add, sub, mul, div.
    """

    try:

        if operation == "add":
            result = first_num + second_num

        elif operation == "sub":
            result = first_num - second_num

        elif operation == "mul":
            result = first_num * second_num

        elif operation == "div":

            if second_num == 0:
                return {
                    "error":
                    "Division by zero"
                }

            result = first_num / second_num

        else:
            return {
                "error":
                f"Unsupported operation: {operation}"
            }

        return {
            "first_num": first_num,
            "second_num": second_num,
            "operation": operation,
            "result": result
        }

    except Exception as ex:
        return {
            "error": str(ex)
        }


@tool
def get_stock_price(symbol: str) -> dict:
    """ Get latest stock price.Example:AAPL,MSFT,TSLA """
    url = ("https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=C9PE94QUEW9VWGFM")
    response = requests.get(url, timeout=30)
    return response.json()


# =====================================================
# Tool Binding
# =====================================================

tool_list = [search_tool, calculator, get_stock_price]
llm_with_tools = llm.bind_tools(tool_list)
tool_node = ToolNode(tool_list)


# =====================================================
# Chatbot Node
# =====================================================

def chatbot(state: ChatState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}


# =====================================================
# Graph
# =====================================================

graph_builder = StateGraph(ChatState)
graph_builder.add_node( "chatbot",chatbot)
graph_builder.add_node("tools",tool_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges( "chatbot", tools_condition)
graph_builder.add_edge( "tools", "chatbot")

# =====================================================
# SQLite Memory
# =====================================================

connection = sqlite3.connect("chatbot_memory.db",check_same_thread=False)
checkpointer = SqliteSaver(connection)
graph = graph_builder.compile(checkpointer=checkpointer)

def retriveAll_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(
            checkpoint.config["configurable"]["thread_id"]
        )

    return list(all_threads)
# =====================================================
# Settings
# =====================================================

# settings: RunnableConfig = { "configurable": {"thread_id": "test3" }}

# # =====================================================
# # Test
# # =====================================================

# for event in graph.stream(
#     {
#         "messages": [
#             HumanMessage(content="What is stock price today of JIO?")
#         ]
#     },
#     config=settings,
#     stream_mode="updates"
# ):
#     # print(event)
#     if "chatbot" in event:
#          output = event["chatbot"]
#          if "messages" in output:
#                current_reply = output["messages"]
#                print(current_reply[-1].content)
      