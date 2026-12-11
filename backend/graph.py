
from langgraph.graph import StateGraph, START, END

from backend.state import State

from backend.nodes import (
    decide_retrieval,
    route_after_decide,
    generate_direct,
    retrieve,
    is_relevant,
    route_after_relevance,
    generate_from_context,
    no_answer_found,
    is_sup,
    route_after_issup,
    revise_answer,
    is_use,
    route_after_isuse,
    rewrite_question,
)


# ============================================================
# 1. INITIALIZE STATE GRAPH
# ============================================================

workflow = StateGraph(State)


# ============================================================
# 2. REGISTER NODES
# ============================================================

workflow.add_node("decide_retrieval", decide_retrieval)

workflow.add_node("generate_direct", generate_direct)

workflow.add_node("retrieve", retrieve)

workflow.add_node("is_relevant", is_relevant)

workflow.add_node("generate_from_context", generate_from_context)

workflow.add_node("no_answer_found", no_answer_found)

workflow.add_node("is_sup", is_sup)

workflow.add_node("revise_answer", revise_answer)

workflow.add_node("is_use", is_use)

workflow.add_node("rewrite_question", rewrite_question)


# ============================================================
# 3. DEFINE GRAPH ENTRY POINT
# ============================================================

workflow.add_edge(START, "decide_retrieval")


# ============================================================
# 4. RETRIEVAL DECISION ROUTING
# ============================================================

workflow.add_conditional_edges(
    "decide_retrieval",
    route_after_decide,
    {
        "generate_direct": "generate_direct",
        "retrieve": "retrieve",
    },
)

# Direct answer branch ends the workflow.
workflow.add_edge("generate_direct", END)


# ============================================================
# 5. RETRIEVAL AND RELEVANCE ROUTING
# ============================================================

workflow.add_edge("retrieve", "is_relevant")

workflow.add_conditional_edges(
    "is_relevant",
    route_after_relevance,
    {
        "generate_from_context": "generate_from_context",
        "rewrite_question": "rewrite_question",
        "no_answer_found": "no_answer_found",
    },
)


# ============================================================
# 6. NO ANSWER BRANCH
# ============================================================

workflow.add_edge("no_answer_found", END)


# ============================================================
# 7. GENERATION AND IsSUP VERIFICATION
# ============================================================

workflow.add_edge(
    "generate_from_context",
    "is_sup",
)

workflow.add_conditional_edges(
    "is_sup",
    route_after_issup,
    {
        # Fully supported -> proceed to usefulness check.
        "accept_answer": "is_use",

        # Partially supported / unsupported -> revise.
        "revise_answer": "revise_answer",

        # Maximum revision attempts reached.
        "no_answer_found": "no_answer_found",
    },
)

# Revision loop: revised answer is verified again.
workflow.add_edge(
    "revise_answer",
    "is_sup",
)


# ============================================================
# 8. IsUSE ROUTING
# ============================================================

workflow.add_conditional_edges(
    "is_use",
    route_after_isuse,
    {
        # Useful answer -> finish workflow.
        "END": END,

        # Not useful -> try a rewritten retrieval query.
        "rewrite_question": "rewrite_question",

        # Rewrite attempts exhausted.
        "no_answer_found": "no_answer_found",
    },
)


# ============================================================
# 9. QUERY REWRITING LOOP
# ============================================================

workflow.add_edge(
    "rewrite_question",
    "retrieve",
)


# ============================================================
# 10. COMPILE GRAPH
# ============================================================

app = workflow.compile()
