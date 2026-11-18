from langgraph.graph import END, START, StateGraph
from typing import TypedDict
from pydantic import BaseModel
from langchain_ollama import ChatOllama

llmodel = ChatOllama(model="gemma3")


class MyState(TypedDict):
    request: str
    route: str
    answer: str