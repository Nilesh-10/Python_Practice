# 📚 Enterprise RAG Academic Research Engine

An advanced, full-stack Retrieval-Augmented Generation (RAG) system engineered for high-performance localized text processing and contextual LLM orchestration. This platform allows researchers to upload multi-page academic publications (PDFs), instantly index them into a localized vector database, and perform semantic Q&A with real-time page-level source citations.

---

## 🏗️ System Architecture & Workflow

```text
               ┌────────────────────────────────────────────────────────┐
               │         1. INGESTION PHASE (100% LOCAL ✅)             │
               │                                                        │
               │  [PDF Document] ➔ [PyPDF Semantic Extraction]          │
               │  ➔ [HuggingFace Embeddings] ➔ [ChromaDB Storage]       │
               └────────────────────────────────────────────────────────┘
                                           │
                                           ▼
               ┌────────────────────────────────────────────────────────┐
               │          2. SEARCH PHASE (100% LOCAL ✅)               │
               │                                                        │
               │  User Question ➔ Cosine Similarity Search ➔ Chunks     │
               └────────────────────────────────────────────────────────┘
                                           │
                                           ▼
               ┌────────────────────────────────────────────────────────┐
               │               3. REASONING & GENERATION                │
               │                                                        │
               │  Question + Retrieved Context ➔ Strict Prompt Guard    │
               │  ➔ [Groq Engine: Llama-3.1-8b-Instant] ➔ Citations     │
               └────────────────────────────────────────────────────────┘
```

### Key Technical Highlights
* **Asynchronous Chunking:** Built using FastAPI's asynchronous streaming `UploadFile` buffer protocol to manage multi-hundred page documents efficiently without thread stalling.
* **Semantic Guardrails:** Implemented character-overlapping recursive partitioning to eliminate historical contextual fragmentation at data boundaries.
* **Deterministic Responses:** Enforced a strict low-temperature constraint (`0.2`) combined with customized zero-shot context prompt templates to completely eliminate LLM hallucinations.
* **Page-Level Traceability:** Engineered metadata lookup parsers that append document source coordinates directly to generated responses for academic audit validation.

---

## 🛠️ Technology Stack

* **Backend Framework:** FastAPI (Python 3.9+)
* **Asynchronous Server:** Uvicorn
* **Orchestration Framework:** LangChain (LCEL Expression Language)
* **Embedding Model Vectorization:** `all-MiniLM-L6-v2` via HuggingFace
* **Vector Database Cache:** ChromaDB
* **Reasoning Model Interface:** Groq API Client Hub (`llama-3.1-8b-instant`)
* **Frontend Visualization Panel:** Streamlit Web UI Dashboard

---

## 🚀 Installation & Local Environment Setup

### 1. Clone the Directory Layout
Ensure you have a clean workspace organization:
```bash
git clone <your-repository-url>
cd RAG_Project
```

### 2. Configure Your Isolated Python Environment
Initialize and activate your local environment context:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Deploy Dependency Requirements
Install the parent framework stack modules:
```bash
python3 -m pip install -r requirements.txt
```

### 4. Inject Environment Variables
Create a hidden configuration text file named **`.env`** in the root directory:
```text
RAG_PROJECT=gsk_your_actual_groq_api_key_here
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
```
*(Note: The offline indicators force the embedding system to trust local vector cache matrices exclusively, bypassing college firewall barriers).*

---

## 🏃 Execution Protocol

This full-stack system requires two parallel terminal session workers running simultaneously:

### Execution Instance A: Launch the FastAPI Engine Backend
Open your first terminal tab, ensure `(.venv)` is active, and boot the endpoint router:
```bash
python3 -m uvicorn main:app --reload
```
* **Interactive Endpoint Test Interface (Swagger UI Docs):** Open your browser and navigate to `http://127.0.0` to test parameters directly.

### Execution Instance B: Launch the Interactive User View Frontend
Open a second terminal window tab, reactivate your environment variables, and run the UI manager:
```bash
python3 -m streamlit run app.py
```
* **Production UI View Dashboard URL:** Access the localized graphics panel directly at `http://localhost:8501`.

---

## 📊 Core API Endpoints Specification

* **`POST /v1/documents/upload`**  
  Accepts a multipart file upload payload (`PDF`). Parses raw strings streamingly, processes empty fragment cleanups, and ingests vector matrices into ChromaDB.
* **`POST /v1/documents/query`**  
  Accepts a raw query string. Performs semantic text searches, maps top-$k$ document overlaps, and triggers generative inference reasoning with full citations. 

---

 