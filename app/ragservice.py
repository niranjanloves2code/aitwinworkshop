import os
import chromadb
from pypdf import PdfReader

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="ai_twin_resume")

def load_and_chunk_pdf(pdf_path: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    reader = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += text + "\n"

    chunks = []
    start = 0
    while start < len(full_text):
        end = start + chunk_size
        chunks.append(full_text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]

def ingest_resume(pdf_path: str = "data/resume.pdf") -> int:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Resume not found at {pdf_path}")

    chunks = load_and_chunk_pdf(pdf_path)
    existing = collection.get()
    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    collection.add(
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))],
        metadatas=[{"source": os.path.basename(pdf_path), "chunk_id": i} for i in range(len(chunks))]
    )
    return len(chunks)

def retrieve_context(query: str, top_k: int = 3) -> list[str]:
    results = collection.query(query_texts=[query], n_results=top_k)
    return results["documents"][0] if results["documents"] else []