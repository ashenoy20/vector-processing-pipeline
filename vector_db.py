
import hashlib
from pathlib import Path
from datetime import datetime
import chromadb
from chromadb.utils import embedding_functions
from config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL
from extractors import extract_text
import utils

# Persistent client
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

# Embedding function: Chroma will embed docs internally
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=EMBEDDING_MODEL
)

# Collection with embedding function
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_fn
)

def add_file_content_to_vector_db(paths):
    for path_str in paths:
        path = Path(path_str)
        text = extract_text(path)
        if not text.strip():
            continue

        chunks = utils.chunk_text(text)
        upsert_chunks(path, chunks)

def add_google_doc_content_to_vector_db(docs, raw_text):
    for doc in docs:
        text = raw_text[doc]
        chunks = utils.chunk_text(text)
        upsert_chunks(doc, chunks)


def unique_id(key):
    """Generate a unique base ID for a file."""
    return hashlib.sha256(str(key).encode()).hexdigest()

def upsert_chunks(entity, chunks):
    """
    Upsert multiple text chunks with corresponding metadata.
    Each chunk gets a unique ID based on file + index.
    
    Args:
        file_path: Path or string identifying source file.
        chunks: List of text chunks.
        metadatas: List of metadata dicts, one per chunk.
    """

    metadatas = [
        {
            "source_path": str(entity),
            "chunk_index": idx,
        }
        for idx in range(len(chunks))
    ]
    
    base_id = unique_id(entity)
    ids = [f"{base_id}_{i}" for i in range(len(chunks))]
    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

def delete_vectors_for_entity(key):
    """Delete all vectors whose IDs start with this file's base ID."""
    base_id = unique_id(key)
    # Chroma doesn't support regex in where clauses, so we need to get all and filter
    # Get all documents and filter by ID pattern in Python
    results = collection.get()
    if results['ids']:
        # Filter IDs that start with the base_id
        matching_ids = [id for id in results['ids'] if id.startswith(f"{base_id}_")]
        if matching_ids:
            collection.delete(ids=matching_ids)
