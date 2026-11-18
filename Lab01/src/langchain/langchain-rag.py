from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import OpenAIEmbeddings
import langchain_core
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama , OllamaEmbeddings 
from langchain_core.runnables import RunnableParallel , RunnableSequence , RunnableMap , RunnablePassthrough , RunnableLambda
from langchain_core.prompts import PromptTemplate

load=PyPDFLoader("../docs/Leave-Policy.pdf")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
docs = text_splitter.split_documents(load.load())
embedding = OllamaEmbeddings(model="nomic-embed-text")
vectorstore = Chroma.from_documents(documents=docs, embedding=embedding)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

chat_ollama = ChatOllama(model="gemma3:latest", temperature=0.7)

parallel_chain=RunnableParallel(
    {
        "context": retriever,
        "question": RunnablePassthrough(),
    }
)
prompt_template = PromptTemplate(
    input_variables=["context", "question"],
    template="You are a helpful assistant.\n{context}\n{question}"
)

runnableSequence=parallel_chain |prompt_template |chat_ollama

result=runnableSequence.invoke("What is the leave policy?")
print(result)