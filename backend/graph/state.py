
from typing import List, TypedDict, Literal
from langchain_core.documents import Document


class State(TypedDict, total=False):
    # User question
    question: str

    # Retrieval decision
    need_retrieval: bool
    retrieval_query: str
    rewrite_tries: int

    # Retrieved documents
    docs: List[Document]
    relevant_docs: List[Document]
    context: str

    # Generated answer
    answer: str

    # Answer support verification (IsSUP)
    issup: Literal[
        "fully_supported",
        "partially_supported",
        "no_support"
    ]
    evidence: List[str]
    retries: int

    # Answer usefulness verification (IsUSE)
    isuse: Literal["useful", "not_useful"]
    use_reason: str
