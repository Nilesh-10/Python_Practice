import streamlit as st
import requests
import os

# 1. Global Setup and Constants
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Academic RAG Research Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Academic RAG Research Engine")
st.caption("Local Contextual Vectorization & LLM Orchestration Backend")

# 2. Layout Architecture: Sidebar for Document Handling
with st.sidebar:
    st.header("Document Control Center")
    uploaded_file = st.file_uploader("Upload reference research paper (PDF Only)", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("Process & Ingest Document", use_container_width=True):
            with st.spinner("Executing semantic parsing pipelines..."):
                try:
                    # Package the binary file stream to send over HTTP multipart data layout
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    response = requests.post(f"{BACKEND_URL}/v1/documents/upload", files=files)
                    
                    if response.status_code == 201:
                        res_data = response.json()
                        st.success(f"Success! {res_data.get('message')}")
                    else:
                        st.error(f"Ingestion Failed: {response.json().get('detail')}")
                except Exception as e:
                    st.error(f"Could not connect to FastAPI server: {str(e)}")

# 3. Main Workspace Panel: Chat History Interface Architecture
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render existing chat streams
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "references" in message and message["references"]:
            with st.expander("📌 View Data Source Citations"):
                for ref in message["references"]:
                    st.write(f"📄 File: `{ref.get('source')}` | Page: **{ref.get('page')}**")

# Capture fresh prompt inputs
if user_query := st.chat_input("Ask a question regarding the uploaded documentation..."):
    # Display user query in layout
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # Fetch response block from FastAPI Backend
    with st.chat_message("assistant"):
        with st.spinner("Querying local context and generating response..."):
            try:
                # Query parameters construction pattern
                params = {"user_query": user_query}
                response = requests.post(f"{BACKEND_URL}/v1/documents/query", params=params)
                
                if response.status_code == 200:
                    api_data = response.json()
                    answer = api_data.get("result")
                    citations = api_data.get("references_used", [])
                    
                    # Render response components
                    st.markdown(answer)
                    if citations:
                        with st.expander("📌 View Data Source Citations"):
                            for ref in citations:
                                # Extract just the file name out of the absolute file paths
                                file_name = os.path.basename(ref.get('source')) if ref.get('source') else 'Unknown'
                                st.write(f"📄 File: `{file_name}` | Page: **{ref.get('page')}**")
                    
                    # Store session memory array safely
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "references": citations
                    })
                else:
                    err_msg = response.json().get("detail", "Unknown server calculation error.")
                    st.error(f"Backend Exception: {err_msg}")
            except Exception as e:
                st.error(f"Connection Breakdown: Ensure your Uvicorn server is active on port 8000. ({str(e)})")
