"""
ingest.py
One-time script to ingest all knowledge base documents into ChromaDB.
Run this before starting the Streamlit app.

Usage:
    python ingest.py
"""
import sys
import logging
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("ingest")


def main():
    print("\n" + "=" * 60)
    print("  Persona Support Agent — Knowledge Base Ingestion")
    print("=" * 60)

    # Late import so dotenv is loaded first
    from src.rag_pipeline import LocalRAGPipeline
    from src.config import DATA_DIR

    # Check data directory
    if not DATA_DIR.exists():
        logger.error("Data directory not found: %s", DATA_DIR)
        logger.error("Create the data/ directory and add your support documents.")
        sys.exit(1)

    # Initialize pipeline
    print(f"\n📁 Data directory:  {DATA_DIR}")
    print(f"🗄️  ChromaDB path:   ./chroma_db\n")

    pipeline = LocalRAGPipeline()

    # Run ingestion
    print("Starting ingestion...\n")
    results = pipeline.ingest_all_documents(DATA_DIR)

    if not results:
        print("⚠️  No documents were ingested. Check that data/ contains .txt, .md, or .pdf files.")
        sys.exit(1)

    # Print summary table
    print("\n" + "-" * 50)
    print(f"{'File':<35} {'Chunks':>8}")
    print("-" * 50)
    total_chunks = 0
    for filename, count in sorted(results.items()):
        status = "✅" if count > 0 else "⚠️ "
        print(f"{status} {filename:<33} {count:>6}")
        total_chunks += count

    print("-" * 50)
    print(f"{'TOTAL NEW CHUNKS':<35} {total_chunks:>8}")
    print("-" * 50)

    # Final stats
    stats = pipeline.get_collection_stats()
    print(f"\n📊 Vector store totals:")
    print(f"   Collection name:   {stats['collection']}")
    print(f"   Total chunks stored: {stats['total_chunks']}")
    print(f"   DB path:           {stats['db_path']}")

    print("\n✅ Ingestion complete! You can now run: streamlit run app.py")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
