from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import (
    DOCUMENTS_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


def load_documents():

    documents = []

    pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {DOCUMENTS_DIR}"
        )

    for pdf_file in pdf_files:

        loader = PyPDFLoader(str(pdf_file))

        loaded_pages = loader.load()

        documents.extend(loaded_pages)

    return documents


def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def process_documents():

    documents = load_documents()

    chunks = split_documents(documents)

    print(f"Total PDF pages loaded: {len(documents)}")
    print(f"Total document chunks created: {len(chunks)}")

    return chunks