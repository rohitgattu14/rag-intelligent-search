"""
RAG Engine - Core logic for document ingestion, embedding, and retrieval.
Uses: LangChain + ChromaDB + Groq (Free LLM) via API
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional

# LangChain imports
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    CSVLoader,
)
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document

from groq import Groq

# ─── Configuration ────────────────────────────────────────────────────────────
CHROMA_DB_PATH = "./chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K_RESULTS = 5
GROQ_MODEL = "llama-3.1-8b-instant"  # Free model on Groq

# ─── Embedding Model ──────────────────────────────────────────────────────────
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

# ─── Vector Store ─────────────────────────────────────────────────────────────
def get_vector_store(embeddings=None):
    if embeddings is None:
        embeddings = get_embeddings()
    return Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings,
        collection_name="rag_documents",
    )

# ─── Document Loaders ─────────────────────────────────────────────────────────
LOADERS = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".docx": Docx2txtLoader,
    ".csv": CSVLoader,
    ".md": TextLoader,
}

def load_document(file_path: str) -> List[Document]:
    ext = Path(file_path).suffix.lower()
    loader_cls = LOADERS.get(ext)
    if not loader_cls:
        raise ValueError(f"Unsupported file type: {ext}. Supported: {list(LOADERS.keys())}")
    loader = loader_cls(file_path)
    return loader.load()

# ─── Text Chunking ────────────────────────────────────────────────────────────
def split_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    return splitter.split_documents(docs)

# ─── Ingest Pipeline ──────────────────────────────────────────────────────────
def ingest_document(file_path: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
    file_path = str(file_path)
    filename = Path(file_path).name

    raw_docs = load_document(file_path)

    for doc in raw_docs:
        doc.metadata["source_file"] = filename
        doc.metadata["file_path"] = file_path
        if metadata:
            doc.metadata.update(metadata)

    chunks = split_documents(raw_docs)

    for i, chunk in enumerate(chunks):
        chunk_id = hashlib.md5(f"{filename}_{i}_{chunk.page_content[:50]}".encode()).hexdigest()
        chunk.metadata["chunk_id"] = chunk_id
        chunk.metadata["chunk_index"] = i
        chunk.metadata["total_chunks"] = len(chunks)

    embeddings = get_embeddings()
    vector_store = get_vector_store(embeddings)
    vector_store.add_documents(chunks)
    vector_store.persist()

    return {
        "status": "success",
        "filename": filename,
        "pages": len(raw_docs),
        "chunks": len(chunks),
        "message": f"✅ Ingested '{filename}': {len(raw_docs)} page(s) → {len(chunks)} chunks stored.",
    }

# ─── Retrieval ────────────────────────────────────────────────────────────────
def retrieve_relevant_chunks(query: str, top_k: int = TOP_K_RESULTS) -> List[Document]:
    embeddings = get_embeddings()
    vector_store = get_vector_store(embeddings)
    results = vector_store.similarity_search_with_score(query, k=top_k)
    filtered = [doc for doc, score in results if score < 1.0]
    return filtered if filtered else [doc for doc, _ in results]

# ─── Context Builder ──────────────────────────────────────────────────────────
def build_context(chunks: List[Document]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk.metadata.get("source_file", "Unknown")
        page = chunk.metadata.get("page", "")
        page_info = f", page {page+1}" if page != "" else ""
        parts.append(f"[Source {i}: {source}{page_info}]\n{chunk.page_content.strip()}")
    return "\n\n---\n\n".join(parts)

# ─── Groq LLM Response ────────────────────────────────────────────────────────
def generate_answer(query: str, context: str, api_key: str) -> str:
    client = Groq(api_key=api_key)

    system_prompt = """You are an intelligent enterprise search assistant powered by RAG (Retrieval-Augmented Generation).

Your job:
- Answer the user's question ONLY using the provided context excerpts.
- Be accurate, concise, and cite which source(s) you used (e.g., "According to Source 1...").
- If the context doesn't contain enough information, clearly say so.
- Format your response with clear structure when the answer is complex.
- Never hallucinate or make up facts not present in the context."""

    user_message = f"""Context from retrieved documents:
{context}

User Question: {query}

Please provide a thorough, accurate answer based solely on the context above."""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        max_tokens=1500,
    )
    return response.choices[0].message.content

# ─── Full RAG Query Pipeline ──────────────────────────────────────────────────
def rag_query(query: str, api_key: str, top_k: int = TOP_K_RESULTS) -> Dict[str, Any]:
    if not query.strip():
        return {"error": "Query cannot be empty."}

    chunks = retrieve_relevant_chunks(query, top_k=top_k)
    if not chunks:
        return {
            "answer": "No relevant documents found. Please upload documents first.",
            "sources": [],
            "chunks_used": 0,
        }

    context = build_context(chunks)
    answer = generate_answer(query, context, api_key)

    sources = []
    seen = set()
    for chunk in chunks:
        src = chunk.metadata.get("source_file", "Unknown")
        if src not in seen:
            seen.add(src)
            sources.append({
                "file": src,
                "page": chunk.metadata.get("page", "N/A"),
                "preview": chunk.page_content[:200] + "...",
            })

    return {
        "answer": answer,
        "sources": sources,
        "chunks_used": len(chunks),
        "context_preview": context[:500] + "..." if len(context) > 500 else context,
    }

# ─── List Indexed Documents ───────────────────────────────────────────────────
def list_indexed_documents() -> List[Dict]:
    try:
        embeddings = get_embeddings()
        vector_store = get_vector_store(embeddings)
        collection = vector_store._collection
        results = collection.get(include=["metadatas"])

        files = {}
        for meta in results["metadatas"]:
            fname = meta.get("source_file", "Unknown")
            if fname not in files:
                files[fname] = {"filename": fname, "chunks": 0}
            files[fname]["chunks"] += 1

        return list(files.values())
    except Exception:
        return []

# ─── Delete a document ────────────────────────────────────────────────────────
def delete_document(filename: str) -> Dict[str, Any]:
    try:
        embeddings = get_embeddings()
        vector_store = get_vector_store(embeddings)
        collection = vector_store._collection
        results = collection.get(include=["metadatas"])

        ids_to_delete = [
            results["ids"][i]
            for i, meta in enumerate(results["metadatas"])
            if meta.get("source_file") == filename
        ]

        if ids_to_delete:
            collection.delete(ids=ids_to_delete)
            vector_store.persist()
            return {"status": "success", "message": f"Deleted '{filename}' ({len(ids_to_delete)} chunks removed)."}
        return {"status": "not_found", "message": f"'{filename}' not found in index."}
    except Exception as e:
        return {"status": "error", "message": str(e)}
