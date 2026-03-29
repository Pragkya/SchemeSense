import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA

KNOWLEDGE_BASE_DIR = "./knowledge_base"
CHROMA_DB_DIR = "./vectordb"

# Ensure the embeddings use the specific llama3.1:3b model running locally via Ollama
embeddings = OllamaEmbeddings(model="llama3.2:3b")
llm = Ollama(model="llama3.2:3b")

def get_vector_store():
    return Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)

def ingest_pdfs():
    if not os.path.exists(KNOWLEDGE_BASE_DIR):
        return {"status": "error", "message": "knowledge_base folder not found"}
    
    documents = []
    # Loop over all PDF files in knowledge base folder
    for file in os.listdir(KNOWLEDGE_BASE_DIR):
        if file.endswith(".pdf"):
            print(f"Loading {file}...")
            loader = PyPDFLoader(os.path.join(KNOWLEDGE_BASE_DIR, file))
            documents.extend(loader.load())
            
    if not documents:
        return {"status": "error", "message": "No PDFs found in knowledge_base"}
        
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(documents)
    
    # Store chunks into chroma db
    Chroma.from_documents(documents=splits, embedding=embeddings, persist_directory=CHROMA_DB_DIR)
    
    return {"status": "success", "message": f"Successfully ingested {len(documents)} document pages into {len(splits)} chunks."}

def evaluate_user_eligibility(user_details: dict):
    # Construct a context-rich query using the user profile
    query = f"""
    I am a {user_details.get('age', 'unknown')} year old {user_details.get('profile_type', 'individual')} 
    from {user_details.get('state', 'India')}. 
    My income is {user_details.get('income', 'unknown')} and my category is {user_details.get('category', 'unknown')}.
    Additional details/Needs: {user_details.get('additional_details', 'None')}.
    Based on the retrieved scheme documents, what government schemes am I eligible for? 
    Ensure you only recommend schemes I qualify for. Explain why I qualify, list the benefits, the required documents, and next steps.
    """
    
    vectorstore = get_vector_store()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    
    template = """
    You are an AI assistant helping Indians and MSMEs quickly find and understand government schemes.
    Use the following pieces of knowledge base context to answer the user's eligibility question.
    If they are not eligible for the schemes mentioned, say so clearly. Do not make up any schemes not present in the context.
    
    Format your response nicely, including:
    - Scheme Name
    - Eligibility Logic (Why they qualify)
    - Benefits
    - Required Documents
    - Next Steps

    Knowledge context:
    {context}
    
    User Questions/Profile:
    {question}
    
    Response:
    """
    QA_CHAIN_PROMPT = PromptTemplate.from_template(template)
    
    qa_chain = RetrievalQA.from_chain_type(
        llm,
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
    )
    
    result = qa_chain.invoke({"query": query})
    return result["result"]

def chat_about_scheme(question: str):
    vectorstore = get_vector_store()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    template = """
    You are a Scheme Eligibility Copilot. Provide accurate answers based on the context.
    Context:
    {context}
    
    User: {question}
    Answer:
    """
    QA_CHAIN_PROMPT = PromptTemplate.from_template(template)

    qa_chain = RetrievalQA.from_chain_type(
        llm,
        retriever=retriever,
        chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
    )
    
    result = qa_chain.invoke({"query": question})
    return result["result"]
