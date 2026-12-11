from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from backend.config import (
    EMBEDDING_MODEL,
    RETRIEVER_K,
)

from backend.document_processor import process_documents


def create_embeddings():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={
            "device": "cpu"
        },
        encode_kwargs={
            "normalize_embeddings": True
        },
    )

    return embeddings


def create_vector_store():

    # Process the PDF documents
    chunks = process_documents()

    # Initialize embedding model
    embeddings = create_embeddings()

    # Create FAISS vector database
    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
    )

    return vector_store


def create_retriever(vector_store):

    retriever = vector_store.as_retriever(
        search_kwargs={
            "k": RETRIEVER_K
        }
    )

    return retriever