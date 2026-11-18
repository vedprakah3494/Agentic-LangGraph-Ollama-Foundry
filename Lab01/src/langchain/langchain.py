import os

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

load_dotenv()

def get_ollama_model():
    return os.getenv("ollama_model", "gemma3:latest")

def get_langchain_chain():
    llm = ChatOllama(model=get_ollama_model(), temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant."),
        ("user", "Answer this question concisely: {question}"),
    ])
    chain = prompt | llm

    return chain

def rag_chain( input_text: str):
     embeddings = OllamaEmbeddings(model="nomic-embed-text")
     chat_ollama = ChatOllama(model=get_ollama_model(), temperature=0.7)
     pdf_reader = PdfReader("../docs/Leave-Policy.pdf")
     documents = []
     for page in pdf_reader.pages:
         documents.append(Document(page_content=page.extract_text()))
     text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=120)
     texts = text_splitter.split_documents(documents)

     vector_store = Chroma.from_documents(
        documents=texts,
        embedding=embeddings,
        persist_directory=".chroma_db"
     )
     retriever = vector_store.as_retriever(search_kwargs={"k": 3})
     context = retriever.invoke(input_text)
     answer = chat_ollama.invoke(f"Answer the following question based on the context: {context}\nQuestion: {input_text}")
     return answer  

if __name__ == "__main__":
    # chain = get_langchain_chain()
    # response = chain.invoke({"question": "What is LangChain?"})
    # print(response.content)
    input_text = "What is the leave policy?"
    answer = rag_chain(input_text)
    print(f"Answer: {answer.content}")
