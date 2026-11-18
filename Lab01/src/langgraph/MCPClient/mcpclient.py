import asyncio

from typing import Annotated
from typing_extensions import TypedDict

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import (
    StateGraph,
    START,
    END,
    add_messages
)
from langchain_mcp_adapters.client import MultiServerMCPClient


# =====================================================
# State
# =====================================================

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]


# =====================================================
# Graph Builder
# =====================================================

async def build_graph():

    client = MultiServerMCPClient(
            {
                "alphavantage": {
                    "transport": "streamable-http",
                    "url": "https://mcp.alphavantage.co/mcp?apikey=T6T6BQISI6VY2919"
                }
            }
        )
    tools = await client.get_tools()

    print("\nAvailable MCP Tools\n")

    for tool in tools:
        print(tool.name)
        print("Description:", tool.description)

    llm = ChatOllama(
        model="gpt-oss:120b-cloud",
        temperature=0
    )

    llm_with_tools = llm.bind_tools(tools)

    tool_node = ToolNode(tools)

    async def chatbot(state: ChatState):

        response = await llm_with_tools.ainvoke(
            state["messages"]
        )

        return {
            "messages": [response]
        }

    builder = StateGraph(ChatState)

    builder.add_node(
        "chatbot",
        chatbot
    )

    builder.add_node(
        "tools",
        tool_node
    )

    builder.add_edge(
        START,
        "chatbot"
    )

    builder.add_conditional_edges(
        "chatbot",
        tools_condition
    )

    builder.add_edge(
        "tools",
        "chatbot"
    )

    return builder.compile()
# =====================================================
# Chat Loop
# =====================================================

async def main():

    graph = await build_graph()

    print("\nMCP Memory Chat Started")
    print("Type 'exit' to quit\n")

    while True:

        user_input = input("You: ")

        if user_input.lower() in [
            "exit",
            "quit",
            "bye"
        ]:
            break

        result = await graph.ainvoke(
            {
                "messages": [
                    HumanMessage(
                        content=user_input
                    )
                ]
            }
        )

        print(
            "\nAssistant:",
            result["messages"][-1].content
        )
        print()


if __name__ == "__main__":
    asyncio.run(main())