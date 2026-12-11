from typing import List, Literal, TypedDict

from langchain_core.documents import Document


class State(TypedDict):

    # Original user question
    question: str

    # Rewritten query used for retrieval
    retrieval_query: str

    # Retrieval decision
    need_retrieval: bool

    # Retrieved documents
    docs: List[Document]

    # Documents that passed relevance checking
    relevant_docs: List[Document]

    # Combined document context
    context: str

    # Generated answer
    answer: str

    # Answer support verification
    issup: Literal[
        "fully_supported",
        "partially_supported",
        "no_support"
    ]

    # Supporting evidence
    evidence: List[str]

    # Answer revision counter
    retries: int

    # Retrieval rewrite counter
    rewrite_tries: int

    # Answer usefulness evaluation
    isuse: Literal[
        "useful",
        "not_useful"
    ]

    # Explanation for usefulness decision
    use_reason: str