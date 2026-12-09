"""Semantic search over the managed docs, reusing rag-cli's own retrieval.

The pieces come from rag-cli: TextChunker splits long sections, VectorStore
embeds them (bge-small) and searches them in ChromaDB. The only new idea is
that every chunk remembers which doc and section it came from, so results
come back as sections ("articles"), not loose chunks.

The index lives in docs_impact/.index/, in its own collection. It never mixes
with the documents you've loaded into rag-cli (data/vector_db/).
"""

import hashlib
import os
from pathlib import Path

from docs_impact.managed_docs import review_docs
from docs_impact.mcp_server.guide import load_sections
from src.chunker import TextChunker
from src.vector_store import VectorStore

DEFAULT_INDEX_DIR = Path(__file__).resolve().parent.parent / ".index"
COLLECTION = "managed_docs"


def index_dir() -> Path:
    return Path(os.environ.get("DOCS_IMPACT_INDEX_DIR", DEFAULT_INDEX_DIR))


def docs_fingerprint() -> str:
    """A hash of every review-mode doc. If a doc changes, so does this."""
    digest = hashlib.sha256()
    for doc in review_docs():
        digest.update(doc.id.encode())
        digest.update(doc.path.read_bytes())
    return digest.hexdigest()


def open_index() -> VectorStore:
    """Open the index, rebuilding it first if the docs have changed."""
    store = VectorStore(persist_directory=index_dir(), collection_name=COLLECTION)
    fingerprint_file = index_dir() / "fingerprint.txt"
    fingerprint = docs_fingerprint()

    if not fingerprint_file.exists() or fingerprint_file.read_text() != fingerprint:
        store.clear()
        chunker = TextChunker(chunk_size=800, chunk_overlap=100)
        for doc in review_docs():
            for section in load_sections(doc):
                # Prefix the heading path so headings count in search.
                text = f"{section.section_id}\n\n{section.text}"
                chunks = chunker.chunk_text(
                    text, metadata={"doc": doc.id, "section_id": section.section_id}
                )
                store.add_chunks(chunks)
        fingerprint_file.write_text(fingerprint)
    return store


def search_sections(query: str, top_k: int = 5) -> list[dict]:
    """The sections most related to the query, best first, one entry per section."""
    results = open_index().search(query, top_k=top_k * 4)

    best: dict[tuple[str, str], dict] = {}
    for r in results:
        key = (r.metadata["doc"], r.metadata["section_id"])
        if key not in best or r.similarity > best[key]["score"]:
            best[key] = {
                "doc": key[0],
                "section_id": key[1],
                "score": round(r.similarity, 3),
                "matched_text": r.content[:300],
            }
    return sorted(best.values(), key=lambda s: s["score"], reverse=True)[:top_k]
