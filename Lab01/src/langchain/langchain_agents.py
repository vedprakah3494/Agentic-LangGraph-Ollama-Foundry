


from langchain_community import tools
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.prompts import PromptTemplate

@tool
def calculator(a: int, b: int, operation: str) -> float:
    "Performs basic arithmetic operations on two numbers."
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b != 0:
            return a / b
        else:
            raise ValueError("Cannot divide by zero.")
    else:
        raise ValueError("Invalid operation. Please choose add, subtract, multiply, or divide.")

get_weather = tools.get_weather_tool()

llm = ChatOllama(model="gemma3:latest", temperature=0.7)
prompt = PromptTemplate(
    template="You are a helpful assistant.\n{input}",
    input_variables=["input"]
)


agent = create_agent(
    model="openai:gpt-4.1",
    tools=[calculator, get_weather]
)

response = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Pune?"}]}
)

print(response)
