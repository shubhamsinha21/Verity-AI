
from typing import List, Literal

from langchain_core.documents import Document

from backend.config import MAX_RETRIES, MAX_REWRITE_TRIES
from backend.state import State

from backend.prompts import (
    llm,
    should_retrieve_llm,
    decide_retrieval_prompt,
    direct_generation_prompt,
    relevance_llm,
    is_relevant_prompt,
    rag_generation_prompt,
    issup_llm,
    issup_prompt,
    revise_prompt,
    isuse_llm,
    isuse_prompt,
    rewrite_llm,
    rewrite_for_retrieval_prompt,
)

from backend.retrieval import (
    create_vector_store,
    create_retriever,
)


# ============================================================
# 1. LAZY RETRIEVER INITIALIZATION
# ============================================================

# The vector store and retriever will be initialized only
# when the first retrieval request is made.
#
# This avoids loading the embedding model unnecessarily
# when the application is first imported.

_retriever = None


def get_retriever():

    global _retriever

    if _retriever is None:

        vector_store = create_vector_store()

        _retriever = create_retriever(vector_store)

    return _retriever


# ============================================================
# 2. DECIDE WHETHER RETRIEVAL IS REQUIRED
# ============================================================

def decide_retrieval(state: State):

    decision = should_retrieve_llm.invoke(
        decide_retrieval_prompt.format_messages(
            question=state["question"]
        )
    )

    return {
        "need_retrieval": decision.should_retrieve
    }


def route_after_decide(
    state: State
) -> Literal["generate_direct", "retrieve"]:

    return (
        "retrieve"
        if state["need_retrieval"]
        else "generate_direct"
    )


# ============================================================
# 3. DIRECT ANSWER GENERATION
# ============================================================

def generate_direct(state: State):

    out = llm.invoke(
        direct_generation_prompt.format_messages(
            question=state["question"]
        )
    )

    return {
        "answer": out.content
    }


# ============================================================
# 4. RETRIEVE DOCUMENTS
# ============================================================

def retrieve(state: State):

    # Use the rewritten query if available.
    # Otherwise, use the original user question.

    query = (
        state.get("retrieval_query")
        or state["question"]
    )

    retriever = get_retriever()

    docs = retriever.invoke(query)

    return {
        "docs": docs
    }


# ============================================================
# 5. DOCUMENT RELEVANCE FILTER
# ============================================================

def is_relevant(state: State):

    relevant_docs: List[Document] = []

    for doc in state.get("docs", []):

        decision = relevance_llm.invoke(
            is_relevant_prompt.format_messages(
                question=state["question"],
                document=doc.page_content,
            )
        )

        if decision.is_relevant:

            relevant_docs.append(doc)

    return {
        "relevant_docs": relevant_docs
    }


def route_after_relevance(state: State):

    # Relevant documents found.
    if state.get("relevant_docs"):

        return "generate_from_context"

    # No relevant documents.
    # Try rewriting the retrieval query if attempts remain.

    if state.get("rewrite_tries", 0) < MAX_REWRITE_TRIES:

        return "rewrite_question"

    # Retry limit reached.
    return "no_answer_found"


# ============================================================
# 6. GENERATE ANSWER USING DOCUMENT CONTEXT
# ============================================================

def generate_from_context(state: State):

    context = "\n\n---\n\n".join(
        [
            doc.page_content
            for doc in state.get("relevant_docs", [])
        ]
    ).strip()

    if not context:

        return {
            "answer": "No answer found.",
            "context": "",
        }

    out = llm.invoke(
        rag_generation_prompt.format_messages(
            question=state["question"],
            context=context,
        )
    )

    return {
        "answer": out.content,
        "context": context,
    }


# ============================================================
# 7. NO ANSWER FOUND
# ============================================================

def no_answer_found(state: State):

    return {
        "answer": "No answer found.",
        "context": "",
        "issup": "no_support",
        "evidence": [],
        "isuse": "not_useful",
        "use_reason": (
            "No sufficiently relevant or supported answer was found."
        ),
    }


# ============================================================
# 8. IsSUP - VERIFY ANSWER SUPPORT
# ============================================================

def is_sup(state: State):

    decision = issup_llm.invoke(
        issup_prompt.format_messages(
            question=state["question"],
            answer=state.get("answer", ""),
            context=state.get("context", ""),
        )
    )

    return {
        "issup": decision.issup,
        "evidence": decision.evidence,
    }


def route_after_issup(state: State):

    # Fully supported answer -> check usefulness.
    if state.get("issup") == "fully_supported":

        return "accept_answer"

    # Maximum answer revision attempts reached.
    if state.get("retries", 0) >= MAX_RETRIES:

        return "no_answer_found"

    # Partially supported or unsupported answer -> revise.
    return "revise_answer"


# ============================================================
# 9. REVISE ANSWER
# ============================================================

def revise_answer(state: State):

    out = llm.invoke(
        revise_prompt.format_messages(
            question=state["question"],
            answer=state.get("answer", ""),
            context=state.get("context", ""),
        )
    )

    return {
        "answer": out.content,
        "retries": state.get("retries", 0) + 1,
    }


# ============================================================
# 10. IsUSE - CHECK ANSWER USEFULNESS
# ============================================================

def is_use(state: State):

    decision = isuse_llm.invoke(
        isuse_prompt.format_messages(
            question=state["question"],
            answer=state.get("answer", ""),
        )
    )

    return {
        "isuse": decision.isuse,
        "use_reason": decision.reason,
    }


def route_after_isuse(
    state: State
) -> Literal["END", "rewrite_question", "no_answer_found"]:

    # Useful answer -> finish workflow.
    if state.get("isuse") == "useful":

        return "END"

    # No more retrieval rewrites available.
    if state.get("rewrite_tries", 0) >= MAX_REWRITE_TRIES:

        return "no_answer_found"

    # Answer is not useful -> try another retrieval query.
    return "rewrite_question"


# ============================================================
# 11. REWRITE RETRIEVAL QUERY
# ============================================================

def rewrite_question(state: State):

    decision = rewrite_llm.invoke(
        rewrite_for_retrieval_prompt.format_messages(
            question=state["question"],
            retrieval_query=state.get("retrieval_query", ""),
            answer=state.get("answer", ""),
        )
    )

    return {

        # Update retrieval query.
        "retrieval_query": decision.retrieval_query,

        # Increment retrieval rewrite counter.
        "rewrite_tries": state.get("rewrite_tries", 0) + 1,

        # Clear previous retrieval results.
        "docs": [],
        "relevant_docs": [],
        "context": "",
        "answer": "",

        # Reset support verification.
        "retries": 0,
        "issup": "no_support",
        "evidence": [],

        # Reset usefulness evaluation.
        "isuse": "not_useful",
        "use_reason": "",
    }
