


from langchain_core.tools import tool
from langchain_ollama import ChatOllama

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

llm = ChatOllama(model="gemma3:latest", temperature=0.7)
llm.bind_tools([calculator])
result=llm.invoke("What is the result of adding 5 and 3?")
print(result)
