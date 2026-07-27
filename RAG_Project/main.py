import os
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
import shutil
from typing import Annotated
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# LangChain Imports
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# --- Global Configurations & Vector DB Initialization ---
load_dotenv()
UPLOAD_DIR = "data_store"
CHROMA_DIR = "chroma_db"

# 1. Initialize a lightweight, open-source Embedding Model Runs locally. 
# This converts raw text chunks into 384-dimensional vectors
embedding_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Global reference placeholder for our Vector DB
vector_store = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager to initialize directories and load/create Vector DB on startup."""
    global vector_store
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Persistent Chroma DB instance
    vector_store = Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embedding_function
    )
    yield

app = FastAPI(
    title="Enterprise RAG Production Engine",
    description="An localized FastAPI backend performing neural semantic chunking and LLM orchestration.",
    version="1.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Core Endpoint A: Upload & Document Processing Pipeline 
@app.post("/v1/documents/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(file: Annotated[UploadFile, File(description="Upload PDF Only")]):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are currently supported.")
        
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    try:
        # 1. Save uploaded file to disk streamingly
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Extract Text via PyPDF
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        # 3. Chunking Strategy (Overlapping prevents split context loss)
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        final_chunks = text_splitter.split_documents(documents)
        final_chunks = [
        chunk for chunk in final_chunks 
        if chunk.page_content and chunk.page_content.strip() != ""]

# Quick safety check: if everything was somehow empty, stop early
        if not final_chunks:
            raise HTTPException(
            status_code=400, 
            detail="The uploaded PDF contains no parseable text characters."
            )
        # 4. Ingest Chunks into Vector Store
        global vector_store
        vector_store.add_documents(final_chunks)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data Pipeline ingestion failure: {str(e)}")
    finally:
        await file.close()
        
    return {
        "status": "success",
        "message": f"Ingested {len(final_chunks)} semantic chunks from '{file.filename}' into vector storage."
    }

# Core Endpoint B: LangChain LLM Orchestration (The Q&A Engine) 
@app.post("/v1/documents/query", status_code=status.HTTP_200_OK)
async def query_document_context(
    user_query: Annotated[str, Query(min_length=3, description="Ask a question about your documents")]
):
    global vector_store
    
    # 1. Verification: Ensure documents have been uploaded
    # Simple check on chroma collection metadata
    if vector_store is None:
        raise HTTPException(status_code=503, detail="Vector Database is uninitialized.")
        
    try:
        # 2. Configure Retriever (Grabs top 3 most relevant paragraphs using cosine distance)
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        
        # 3. Initialize the LLM (Using free Llama-3-8b via Groq)
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.2, # Low temperature ensures strict factual accuracy based on provided data
            api_key=os.getenv("RAG_PROJECT")
        )
        
        # 4. Architect the Chat Prompt Template
        system_prompt = (
            "You are an advanced academic research assistant. Answer the user's question "
            "using ONLY the following pieces of retrieved context. If you do not know the answer "
            "or if it is not contained in the context, say 'I cannot find this information in the document.' "
            "Do not make up facts.\n\n"
            "Context:\n{context}\n"
        )
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{question}"),
        ])
        
        # Helper: Format docs to single string block
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        # 5. Build LCEL Chain (LangChain Expression Language)
        # This pipes data sequentially: Retrieval -> Context Formatting -> Prompt Fill -> LLM -> Text Output
        rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        # 6. Execute the Pipeline
        ai_response = rag_chain.invoke(user_query)
        
        # 7. Optional debug layer: Let's fetch source document objects to return as citations
        source_documents = retriever.invoke(user_query)
        citations = [
            {"source": doc.metadata.get("source"), "page": doc.metadata.get("page") + 1}
            for doc in source_documents
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM Reasoning Error: {str(e)}")
        
    return {
        "query": user_query,
        "result": ai_response,
        "references_used": citations
    }
