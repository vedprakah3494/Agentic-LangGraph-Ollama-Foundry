from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_core.output_parsers import PydanticOutputParser

class Answer(BaseModel):
    city: str
    temperature: float
    population: int

output_parser = PydanticOutputParser(pydantic_object=Answer)

prompt = PromptTemplate(
    template="You are a helpful assistant.\n{input}\n{format_instructions}",
    input_variables=["input"],
    partial_variables={"format_instructions": output_parser.get_format_instructions()}
)

chat_ollama = ChatOllama(model="gemma3:latest", temperature=0.7)

result = prompt | chat_ollama | output_parser

print(result.invoke({"input": "Tell me about Mumbai?"}))