"""
RAG Intelligent Search - Streamlit Frontend
Run with: streamlit run app.py
"""

import streamlit as st
import tempfile
import os
import sys
import time

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
from rag_engine import ingest_document, rag_query, list_indexed_documents, delete_document

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RAG Intelligent Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main theme */
    .main { background-color: #0f1117; }
    
    .stApp { background: linear-gradient(135deg, #0f1117 0%, #1a1f2e 100%); }
    
    /* Header banner */
    .rag-header {
        background: linear-gradient(90deg, #1e3a5f 0%, #0d7377 50%, #14a085 100%);
        border-radius: 12px;
        padding: 28px 32px;
        margin-bottom: 24px;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .rag-header h1 { color: #fff; font-size: 2rem; margin: 0; font-weight: 700; }
    .rag-header p { color: rgba(255,255,255,0.75); margin: 6px 0 0 0; font-size: 1rem; }
    
    /* Cards */
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-card .number { font-size: 2rem; font-weight: 700; color: #14a085; }
    .metric-card .label { font-size: 0.8rem; color: rgba(255,255,255,0.5); text-transform: uppercase; }
    
    /* Answer box */
    .answer-box {
        background: rgba(20, 160, 133, 0.08);
        border: 1px solid rgba(20, 160, 133, 0.3);
        border-radius: 10px;
        padding: 20px 24px;
        margin: 12px 0;
        color: #e0e0e0;
        line-height: 1.7;
    }
    
    /* Source card */
    .source-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-left: 3px solid #14a085;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
        font-size: 0.9rem;
        color: rgba(255,255,255,0.7);
    }
    
    /* Steps */
    .step-box {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] { background: #131720; border-right: 1px solid rgba(255,255,255,0.08); }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #0d7377, #14a085);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }
    .stButton button:hover { opacity: 0.9; transform: translateY(-1px); }
</style>
""", unsafe_allow_html=True)

# ─── Session State ────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "api_key_verified" not in st.session_state:
    st.session_state.api_key_verified = False

# ─── Sidebar: API Key + Documents ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    api_key = st.text_input(
        "🔑 Groq API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Get yours free at console.groq.com",
    )
    if api_key:
        st.session_state.api_key = api_key
        st.success("API key set ✓")
    
    st.divider()
    
    # ── Upload Documents ──
    st.markdown("## 📁 Upload Documents")
    st.caption("Supported: PDF, TXT, DOCX, CSV, MD")
    
    uploaded_files = st.file_uploader(
        "Drop files here",
        accept_multiple_files=True,
        type=["pdf", "txt", "docx", "csv", "md"],
        label_visibility="collapsed",
    )
    
    if uploaded_files and st.button("📥 Ingest Documents", use_container_width=True):
        if not api_key:
            st.error("Please enter your API key first.")
        else:
            for uf in uploaded_files:
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=os.path.splitext(uf.name)[1]
                ) as tmp:
                    tmp.write(uf.read())
                    tmp_path = tmp.name
                
                with st.spinner(f"Processing {uf.name}..."):
                    try:
                        result = ingest_document(tmp_path, {"original_name": uf.name})
                        st.success(result["message"])
                    except Exception as e:
                        st.error(f"Failed: {uf.name} — {str(e)}")
                    finally:
                        os.unlink(tmp_path)
    
    st.divider()
    
    # ── Indexed Documents ──
    st.markdown("## 📚 Indexed Documents")
    docs = list_indexed_documents()
    
    if docs:
        for doc in docs:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"📄 `{doc['filename']}`")
                st.caption(f"{doc['chunks']} chunks")
            with col2:
                if st.button("🗑️", key=f"del_{doc['filename']}", help="Delete"):
                    res = delete_document(doc["filename"])
                    st.toast(res["message"])
                    st.rerun()
    else:
        st.info("No documents indexed yet.")
    
    st.divider()
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# ─── Main Area ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rag-header">
    <h1>🔍 RAG Intelligent Search</h1>
    <p>Retrieval-Augmented Generation · Semantic Search · Claude AI · ChromaDB</p>
</div>
""", unsafe_allow_html=True)

# ── Metrics row ──
docs_count = len(list_indexed_documents())
total_chunks = sum(d["chunks"] for d in list_indexed_documents()) if docs_count else 0
chat_count = len(st.session_state.chat_history)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="metric-card"><div class="number">{docs_count}</div><div class="label">Documents</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="metric-card"><div class="number">{total_chunks}</div><div class="label">Chunks Indexed</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-card"><div class="number">{chat_count}</div><div class="label">Queries Run</div></div>', unsafe_allow_html=True)
with col4:
    status = "🟢 Ready" if docs_count > 0 else "🟡 Upload Docs"
    st.markdown(f'<div class="metric-card"><div class="number" style="font-size:1.2rem">{status}</div><div class="label">System Status</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──
tab1, tab2, tab3 = st.tabs(["💬 Ask Questions", "📊 How It Works", "🛠️ Architecture"])

# ─── Tab 1: Chat Interface ───────────────────────────────────────────────────
with tab1:
    # Display chat history
    if st.session_state.chat_history:
        for entry in st.session_state.chat_history:
            with st.chat_message("user"):
                st.write(entry["query"])
            with st.chat_message("assistant"):
                st.markdown(f'<div class="answer-box">{entry["answer"]}</div>', unsafe_allow_html=True)
                if entry.get("sources"):
                    with st.expander(f"📎 Sources used ({len(entry['sources'])})"):
                        for s in entry["sources"]:
                            pg = f", Page {s['page']+1}" if s['page'] != 'N/A' else ""
                            st.markdown(f'<div class="source-card">📄 <b>{s["file"]}</b>{pg}<br><small>{s["preview"]}</small></div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding: 48px; color: rgba(255,255,255,0.3);">
            <div style="font-size: 3rem;">🔍</div>
            <div style="font-size: 1.1rem; margin-top: 12px;">Upload documents in the sidebar, then ask anything about them.</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Query input
    query = st.chat_input("Ask a question about your documents...")
    
    if query:
        if not api_key:
            st.error("⚠️ Please enter your Anthropic API key in the sidebar.")
        elif docs_count == 0:
            st.warning("⚠️ Please upload and ingest at least one document first.")
        else:
            with st.spinner("🔍 Searching knowledge base and generating answer..."):
                try:
                    start = time.time()
                    result = rag_query(query, api_key)
                    elapsed = round(time.time() - start, 2)
                    
                    if "error" in result:
                        st.error(result["error"])
                    else:
                        st.session_state.chat_history.append({
                            "query": query,
                            "answer": result["answer"],
                            "sources": result.get("sources", []),
                            "chunks_used": result.get("chunks_used", 0),
                            "elapsed": elapsed,
                        })
                        st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# ─── Tab 2: How It Works ─────────────────────────────────────────────────────
with tab2:
    st.markdown("### 🔄 End-to-End RAG Pipeline")
    
    steps = [
        ("1️⃣", "Document Ingestion", "Upload PDF, DOCX, TXT, or CSV files. The system loads raw text from each page."),
        ("2️⃣", "Text Chunking", f"Documents are split into overlapping chunks ({CHUNK_SIZE if 'CHUNK_SIZE' in dir() else 800} tokens each) using RecursiveCharacterTextSplitter for semantic coherence."),
        ("3️⃣", "Embedding Generation", "Each chunk is converted to a 384-dimensional vector using HuggingFace all-MiniLM-L6-v2 (runs locally, no API cost)."),
        ("4️⃣", "Vector Storage", "Embeddings + text chunks are stored in ChromaDB (local disk-based vector database) with persistent storage."),
        ("5️⃣", "Query Processing", "Your question is embedded using the same model and compared against all stored vectors using cosine similarity."),
        ("6️⃣", "Retrieval", "Top-K most semantically similar chunks are retrieved (ranked by relevance score)."),
        ("7️⃣", "Context Building", "Retrieved chunks are assembled into a structured context block with source attribution."),
        ("8️⃣", "LLM Generation", "Claude (claude-sonnet-4-6) receives the context + your question and generates a grounded, cited answer."),
    ]
    
    for icon, title, desc in steps:
        col1, col2 = st.columns([1, 8])
        with col1:
            st.markdown(f"<div style='font-size:2rem; text-align:center; padding-top:8px'>{icon}</div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="step-box"><b style="color:#14a085">{title}</b><br><span style="color:rgba(255,255,255,0.7); font-size:0.9rem">{desc}</span></div>', unsafe_allow_html=True)

# ─── Tab 3: Architecture ─────────────────────────────────────────────────────
with tab3:
    st.markdown("### 🏗️ Tech Stack")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
**🧠 AI & ML**
- `anthropic` — Claude claude-sonnet-4-6 for generation
- `sentence-transformers` — Local embeddings (free)
- `langchain` — Orchestration framework

**🗄️ Data Layer**
- `chromadb` — Vector database (local)
- `PyPDF2` — PDF parsing
- `docx2txt` — Word document parsing
        """)
    with col2:
        st.markdown("""
**🌐 Frontend**
- `streamlit` — Web UI
- Real-time chat interface
- Source citation display

**📁 Supported Formats**
- PDF (`.pdf`)
- Word Documents (`.docx`)
- Plain Text (`.txt`)
- CSV files (`.csv`)
- Markdown (`.md`)
        """)
    
    st.markdown("### 📁 Project Structure")
    st.code("""
rag-search/
├── app.py                    # Streamlit UI (this file)
├── backend/
│   └── rag_engine.py        # Core RAG logic
├── requirements.txt          # Dependencies
├── chroma_db/               # Auto-created: vector storage
├── data/                    # Optional: pre-load documents here
└── README.md                # Setup guide
    """, language="text")
    
    st.markdown("### 💡 Resume Talking Points")
    points = [
        "Designed ingestion pipeline: document loading → chunking → embedding → vector storage",
        "Implemented semantic search using cosine similarity over ChromaDB vector index",
        "Integrated Claude claude-sonnet-4-6 for context-aware, citation-grounded response generation",
        "Built scalable RAG architecture supporting multiple document formats (PDF, DOCX, TXT, CSV)",
        "Optimized chunk overlap strategy to preserve semantic coherence across splits",
        "Developed full-stack application with real-time chat UI using Streamlit",
    ]
    for p in points:
        st.markdown(f"✅ {p}")
