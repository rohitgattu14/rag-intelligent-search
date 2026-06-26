<<<<<<< HEAD
# 🔍 RAG Intelligent Search

> **Retrieval-Augmented Generation** · Semantic Search · Claude AI · ChromaDB · Streamlit

A production-ready enterprise search assistant that lets you upload documents and ask questions in natural language. Built with LangChain, ChromaDB, Claude AI, and Streamlit.

---

## 🚀 Quick Start (Step-by-Step)

### Step 1: Prerequisites
Make sure you have these installed:
- **Python 3.9+** → [Download](https://www.python.org/downloads/)
- **Git** → [Download](https://git-scm.com/)
- **Anthropic API Key** → [Get one free](https://console.anthropic.com/)

Verify Python:
```bash
python --version   # Should show 3.9 or higher
```

---

### Step 2: Clone / Download the Project
```bash
# If using git:
git clone <your-repo-url>
cd rag-search

# Or just unzip the downloaded folder and cd into it
```

---

### Step 3: Create a Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

---

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```
⏳ This takes 3–5 minutes (downloads PyTorch + ML models). Go grab a coffee!

---

### Step 5: Run the App
```bash
streamlit run app.py
```

Your browser will open automatically at **http://localhost:8501**

---

## 🎯 How to Use

1. **Enter API Key** → Paste your Anthropic API key in the sidebar
2. **Upload Documents** → Click "Browse files" and upload PDFs, TXTs, DOCXs, or CSVs
3. **Click "Ingest Documents"** → System processes and indexes your files
4. **Ask Questions** → Type any question in the chat box
5. **Get Answers** → AI retrieves relevant context and generates a cited answer

---

## 📂 Project Structure

```
rag-search/
├── app.py                    # 🌐 Streamlit web app (main entry point)
├── backend/
│   └── rag_engine.py        # 🧠 Core RAG logic (ingest + query)
├── requirements.txt          # 📦 All dependencies
├── data/                    # 📁 Put sample docs here (optional)
├── chroma_db/               # 🗄️ Auto-created: ChromaDB vector store
└── README.md                # 📖 This file
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    INGESTION PIPELINE                    │
│                                                          │
│  Documents → Load → Chunk → Embed → Store in ChromaDB   │
│   (PDF/TXT)   (LangChain)  (MiniLM)   (local vectors)   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                     QUERY PIPELINE                       │
│                                                          │
│  Question → Embed → Search → Retrieve → Claude → Answer  │
│            (MiniLM)  (cosine)  (Top-K)  (Sonnet)        │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| LLM | Claude claude-sonnet-4-6 (Anthropic) | Answer generation |
| Embeddings | all-MiniLM-L6-v2 (HuggingFace) | Vector encoding |
| Orchestration | LangChain | Pipeline management |
| Vector DB | ChromaDB | Semantic storage & search |
| Frontend | Streamlit | Web UI |
| Doc Parsing | PyPDF, docx2txt | File ingestion |

---

## 💼 Interview Talking Points

**"Walk me through your RAG architecture"**

> "Documents are uploaded and processed through an ingestion pipeline. The text is split into 800-token overlapping chunks using LangChain's RecursiveCharacterTextSplitter to preserve semantic coherence. Each chunk is then encoded into a 384-dimensional embedding vector using the all-MiniLM-L6-v2 model locally. These embeddings are stored in ChromaDB with metadata. When a user asks a question, the query is embedded using the same model and matched against stored vectors using cosine similarity. The top-5 most relevant chunks are retrieved, assembled into a context block with source attribution, and passed to Claude claude-sonnet-4-6, which generates a grounded, citation-aware answer. The response is displayed through a Streamlit web interface."

---

## 🔧 Configuration

Edit `backend/rag_engine.py` to tweak:

```python
CHUNK_SIZE = 800        # Tokens per chunk (increase for denser docs)
CHUNK_OVERLAP = 150     # Overlap between chunks (helps context continuity)
TOP_K_RESULTS = 5       # How many chunks to retrieve per query
MAX_TOKENS = 1500       # Max tokens in Claude's response
```

---

## 🌩️ Cloud Deployment (Optional - AWS)

To deploy on AWS for enterprise use:

1. **Store documents** in S3 instead of local disk
2. **Use AWS Bedrock** instead of Anthropic API directly
3. **Deploy app** on EC2 or ECS (Docker)
4. **Use OpenSearch** instead of ChromaDB for production-scale search

These are bonus points on your resume if you mention them in interviews.

---

## ❓ Troubleshooting

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| `API key invalid` | Double-check key at console.anthropic.com |
| `No documents found` | Click "Ingest Documents" after uploading |
| Port 8501 in use | Run `streamlit run app.py --server.port 8502` |
| Slow first run | HuggingFace model downloads once (~90MB), then cached |

---

## 📄 License

MIT — Free for personal and commercial use.
=======
# rag-intelligent-search
>>>>>>> 82300db30508255bbe8f9952aab5d25d01846349
