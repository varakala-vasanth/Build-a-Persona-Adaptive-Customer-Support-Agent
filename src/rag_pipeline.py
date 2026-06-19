"""
src/rag_pipeline.py
RAG pipeline: document ingestion, chunking, embedding, ChromaDB storage, and retrieval.
"""
import os
import logging
from pathlib import Path
from typing import List, Dict

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from google import genai
import chromadb
from dotenv import load_dotenv

from src.config import (
    GEMINI_EMBED_MODEL,
    CHROMA_DB_PATH,
    DATA_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RESULTS,
    SUPPORTED_EXTENSIONS,
)

load_dotenv()
logger = logging.getLogger(__name__)


class LocalRAGPipeline:
    """
    Manages document ingestion into ChromaDB and semantic retrieval.
    Uses Gemini text-embedding-004 for vector representations.
    """

    def __init__(self, db_path: str = CHROMA_DB_PATH, collection_name: str = "support_kb"):
        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set.")

        self.genai_client = genai.Client(api_key=api_key)
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # use cosine distance
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""],
        )
        logger.info("RAG pipeline initialized. Collection: '%s', DB: %s", collection_name, db_path)

    # ── Embedding ──────────────────────────────────────────────────────────────

    def get_embedding(self, text: str) -> List[float]:
        """Convert text to a dense embedding vector using Gemini."""
        response = self.genai_client.models.embed_content(
            model=GEMINI_EMBED_MODEL,
            contents=text,
        )
        return response.embeddings[0].values

    # ── Document Parsing ───────────────────────────────────────────────────────

    @staticmethod
    def _read_text_file(path: Path) -> str:
        """Read plain text or markdown files."""
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    @staticmethod
    def _read_pdf_file(path: Path) -> str:
        """Extract text from all pages of a PDF."""
        reader = PdfReader(str(path))
        pages = []
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if text:
                pages.append(f"[Page {page_num}]\n{text}")
        return "\n\n".join(pages)

    def parse_document(self, path: Path) -> str:
        """Dispatch to the correct parser based on file extension."""
        ext = path.suffix.lower()
        if ext in {".txt", ".md"}:
            return self._read_text_file(path)
        elif ext == ".pdf":
            return self._read_pdf_file(path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    # ── Ingestion ──────────────────────────────────────────────────────────────

    def ingest_document(self, doc_name: str, content: str) -> int:
        """
        Split content into chunks, embed each chunk, and store in ChromaDB.
        Returns the number of chunks ingested.
        """
        chunks = self.splitter.split_text(content)
        ingested = 0

        for idx, chunk in enumerate(chunks):
            chunk = chunk.strip()
            if not chunk:
                continue

            chunk_id = f"{doc_name}_chunk_{idx}"

            # Skip if already exists (idempotent ingestion)
            existing = self.collection.get(ids=[chunk_id])
            if existing["ids"]:
                logger.debug("Chunk %s already exists, skipping.", chunk_id)
                continue

            embedding = self.get_embedding(chunk)
            self.collection.add(
                ids=[chunk_id],
                embeddings=[embedding],
                metadatas=[{"source": doc_name, "chunk_index": idx}],
                documents=[chunk],
            )
            ingested += 1

        logger.info("Ingested %d new chunks from '%s'", ingested, doc_name)
        return ingested

    def ingest_all_documents(self, data_dir: Path = DATA_DIR) -> Dict[str, int]:
        """
        Scan data_dir for supported files and ingest all of them.
        Returns a dict mapping filename -> chunks ingested.
        """
        results = {}
        files = sorted(
            f for f in data_dir.iterdir()
            if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
        )

        if not files:
            logger.warning("No supported documents found in %s", data_dir)
            return results

        for file_path in files:
            logger.info("Processing: %s", file_path.name)
            try:
                content = self.parse_document(file_path)
                count = self.ingest_document(file_path.name, content)
                results[file_path.name] = count
            except Exception as exc:
                logger.error("Failed to ingest %s: %s", file_path.name, exc)
                results[file_path.name] = 0

        total = sum(results.values())
        logger.info("Ingestion complete. Total new chunks: %d across %d files", total, len(results))
        return results

    # ── Retrieval ──────────────────────────────────────────────────────────────

    def retrieve_context(self, query: str, top_k: int = TOP_K_RESULTS) -> List[Dict]:
        """
        Perform semantic similarity search against the knowledge base.

        Returns:
            List of dicts with keys: text, source, score, chunk_index
            Sorted by score descending (highest relevance first).
        """
        total_docs = self.collection.count()
        if total_docs == 0:
            logger.warning("Vector store is empty. Run ingestion first.")
            return []

        actual_k = min(top_k, total_docs)
        query_vector = self.get_embedding(query)

        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=actual_k,
            include=["documents", "metadatas", "distances"],
        )

        retrieved = []
        if results and results.get("documents") and results["documents"][0]:
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            distances = results["distances"][0] if results.get("distances") else [0.0] * len(docs)

            for doc, meta, dist in zip(docs, metas, distances):
                # ChromaDB cosine distance: 0 = identical, 2 = opposite
                # Convert to similarity score in [0, 1]
                score = max(0.0, 1.0 - (dist / 2.0))
                retrieved.append({
                    "text": doc,
                    "source": meta.get("source", "unknown"),
                    "chunk_index": meta.get("chunk_index", 0),
                    "score": round(score, 4),
                })

        # Sort by score descending
        retrieved.sort(key=lambda x: x["score"], reverse=True)
        logger.info(
            "Retrieved %d chunks. Top score: %.4f (source: %s)",
            len(retrieved),
            retrieved[0]["score"] if retrieved else 0,
            retrieved[0]["source"] if retrieved else "none",
        )
        return retrieved

    def get_collection_stats(self) -> Dict:
        """Return basic stats about the vector store."""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "db_path": CHROMA_DB_PATH,
            "collection": self.collection.name,
        }
