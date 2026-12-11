import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. "
        "Please configure it in your .env file."
    )


# LLM configuration
LLM_MODEL = "openai/gpt-oss-120b"
LLM_TEMPERATURE = 0


# Embedding configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


# Document configuration
DOCUMENTS_DIR = BASE_DIR / "documents"

CHUNK_SIZE = 600
CHUNK_OVERLAP = 150


# Retrieval configuration
RETRIEVER_K = 4


# LangGraph retry configuration
MAX_RETRIES = 10
MAX_REWRITE_TRIES = 3