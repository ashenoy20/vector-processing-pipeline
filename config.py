import os
from pathlib import Path

# Paths - Read from environment variables with sensible defaults
NOTES_DIR = Path(os.getenv("VECTOR_PIPELINE_NOTES_DIR")).resolve()
STATE_FILE = Path(os.getenv("VECTOR_PIPELINE_STATE_FILE")).resolve()
CHROMA_DIR = Path(os.getenv("VECTOR_PIPELINE_CHROMA_DIR")).resolve()
GOOGLE_CRED = Path(os.getenv("VECTOR_PIPELINE_GOOGLE_CRED")).resolve()
TARGET_DRIVE_FOLDER_ID = os.getenv("VECTOR_PIPELINE_DRIVE_FOLDER_ID")

# Chroma Collection Name
COLLECTION_NAME = "notes"

# Embedding model name (Sentence Transformers)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"