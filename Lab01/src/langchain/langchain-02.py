
import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

load_dotenv()

def get_ollama_model():
    return os.getenv("ollama_model", "gemma3:latest")


prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    ("user", "What is the capital of {topic}"),
])


from langchain_core.prompts import PromptTemplate



llm = ChatOllama(model=get_ollama_model(), temperature=0.7)

response = prompt | llm

print(response.invoke({"topic": "india"}).content)                      