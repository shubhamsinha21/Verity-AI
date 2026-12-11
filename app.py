
import streamlit as st
from pathlib import Path

from backend.graph import app as rag_app
from backend.config import DOCUMENTS_DIR


# ============================================================
# 1. PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="NEXUS | Self-RAG Document Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. CUSTOM STYLING
# ============================================================

st.markdown("""
<style>

/* Main application background */
.stApp {
    background:
        radial-gradient(circle at 10% 0%, #172554 0%, transparent 35%),
        radial-gradient(circle at 90% 10%, #312e81 0%, transparent 30%),
        #080d1b;
    color: #e5e7eb;
}

/* Main content width */
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0d1426;
    border-right: 1px solid #25304a;
}

/* Headings */
h1, h2, h3 {
    color: #f8fafc !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(20, 30, 53, 0.78);
    border: 1px solid #283653;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 16px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #5264a8;
    border-radius: 16px;
    background: #111a30;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    border: 1px solid #4659a6;
    background: linear-gradient(110deg, #4338ca, #2563eb);
    color: white;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border: 1px solid #93c5fd;
    transform: translateY(-2px);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    border-bottom: 1px solid #293651;
}

.stTabs [data-baseweb="tab"] {
    background: #111a30;
    border-radius: 9px 9px 0 0;
    padding: 10px 18px;
}

/* Expanders */
.streamlit-expanderHeader {
    background: #121d34;
    border-radius: 10px;
}

/* Custom cards */
.nexus-card {
    background: linear-gradient(
        145deg,
        rgba(25, 38, 68, 0.96),
        rgba(15, 23, 42, 0.96)
    );
    border: 1px solid #2b3b60;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 14px;
}

.hero {
    background: linear-gradient(
        115deg,
        #172554,
        #312e81,
        #1e3a8a
    );
    border: 1px solid #4f5eaa;
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 26px;
    box-shadow: 0 12px 45px rgba(37, 99, 235, 0.15);
}

.hero-title {
    font-size: 32px;
    font-weight: 800;
    color: white;
    letter-spacing: -1px;
}

.hero-subtitle {
    font-size: 15px;
    color: #c7d2fe;
    margin-top: 8px;
}

.metric-card {
    background: #111a30;
    border: 1px solid #2b3b60;
    border-radius: 14px;
    padding: 17px;
    min-height: 108px;
}

.metric-label {
    color: #9ca3af;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #f8fafc;
    font-size: 25px;
    font-weight: 750;
    margin-top: 8px;
}

.metric-note {
    color: #a5b4fc;
    font-size: 11px;
    margin-top: 4px;
}

.trace-card {
    background: #111a30;
    border: 1px solid #2b3b60;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
}

.trace-node {
    color: #c4b5fd;
    font-size: 13px;
    font-weight: 700;
}

.trace-detail {
    color: #cbd5e1;
    font-size: 13px;
    margin-top: 5px;
}

.source-card {
    background: #111a30;
    border: 1px solid #2b3b60;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 10px;
}

.status-pill {
    display: inline-block;
    background: #1e3a8a;
    color: #bfdbfe;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
}

div[data-testid="stStatusWidget"] {
    background: #111a30;
    border: 1px solid #2b3b60;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# 4. SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 8px 0 16px 0;">
        <div style="font-size:28px; font-weight:850;
                    color:#A5B4FC; letter-spacing:1px;">
            🧠 NEXUS
        </div>
        <div style="font-size:11px; font-weight:700;
                    color:#CBD5E1; letter-spacing:1.2px;">
            SELF-RAG DOCUMENT ASSISTANT
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Knowledge Base")

    pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

    st.markdown("""
    <div class="hero">
        <div class="status-pill">● SYSTEM READY</div>

        <div style="font-size:13px; color:#C7D2FE;
                    font-weight:700; letter-spacing:2px;
                    margin-top:18px;">
            NEXUS · SELF-RAG DOCUMENT ASSISTANT
        </div>

        <div class="hero-title" style="margin-top:10px;">
            Intelligence, grounded in your documents.
        </div>

        <div class="hero-subtitle">
            Retrieve relevant knowledge. Verify every answer.
            Explore the intelligence behind every response.
        </div>
    </div>
    """, unsafe_allow_html=True)

    for pdf in pdf_files:
        st.markdown(f"📄 `{pdf.name}`")

    st.divider()

    st.markdown("### System Architecture")

    architecture = [
        "🧠 LangGraph orchestration",
        "🔎 FAISS vector retrieval",
        "📚 HuggingFace embeddings",
        "⚡ Groq LLM",
        "🛡️ Self-RAG verification",
    ]

    for item in architecture:
        st.markdown(item)

    st.divider()

    st.markdown("### Session")

    st.caption(
        f"{len(st.session_state.messages) // 2} conversation turns"
    )

    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.caption("NEXUS · Self-RAG Concept Showcase")


# ============================================================
# 5. HERO SECTION
# ============================================================

st.markdown("""
<div class="hero">
    <div class="status-pill">● SYSTEM READY</div>
    <div class="hero-title">
        Intelligence, grounded in your documents.
    </div>
    <div class="hero-subtitle">
        Ask questions. Retrieve evidence. Verify answers.
        Explore the reasoning workflow behind every response.
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 6. INITIAL GRAPH STATE
# ============================================================

def create_initial_state(question):

    return {
        "question": question,
        "retrieval_query": "",
        "rewrite_tries": 0,
        "need_retrieval": False,
        "docs": [],
        "relevant_docs": [],
        "context": "",
        "answer": "",
        "issup": "no_support",
        "evidence": [],
        "retries": 0,
        "isuse": "not_useful",
        "use_reason": "",
    }


# ============================================================
# 7. NODE DESCRIPTIONS
# ============================================================

def describe_node(node_name, node_data):

    descriptions = {

        "decide_retrieval":
            f"Retrieval required: {node_data.get('need_retrieval')}",

        "generate_direct":
            "Generated an answer without document retrieval.",

        "retrieve":
            f"Retrieved {len(node_data.get('docs', []))} document chunks.",

        "is_relevant":
            f"{len(node_data.get('relevant_docs', []))} relevant chunks identified.",

        "generate_from_context":
            "Generated an answer using retrieved document context.",

        "is_sup":
            f"Grounding verification: {node_data.get('issup')}",

        "revise_answer":
            f"Answer revision attempt: {node_data.get('retries', 0)}",

        "is_use":
            f"Answer usefulness: {node_data.get('isuse')}. "
            f"{node_data.get('use_reason', '')}",

        "rewrite_question":
            f"Rewritten retrieval query: {node_data.get('retrieval_query', '')}",

        "no_answer_found":
            "No sufficiently supported answer was found.",
    }

    return descriptions.get(node_name, "Node executed.")


# ============================================================
# 8. RUN GRAPH AND COLLECT REAL NODE UPDATES
# ============================================================

def run_rag(question):

    initial_state = create_initial_state(question)

    final_state = initial_state.copy()

    execution_trace = []

    for update in rag_app.stream(
        initial_state,
        config={"recursion_limit": 80},
        stream_mode="updates",
    ):

        for node_name, node_data in update.items():

            final_state.update(node_data)

            execution_trace.append({
                "node": node_name,
                "details": describe_node(
                    node_name,
                    node_data,
                ),
            })

    return final_state, execution_trace


# ============================================================
# 9. SOURCE EXTRACTION
# ============================================================

def extract_sources(documents):

    sources = []
    seen = set()

    for doc in documents:

        source_path = doc.metadata.get("source", "Unknown")

        filename = Path(source_path).name

        page = doc.metadata.get("page")

        page_number = int(page) + 1 if page is not None else None

        key = (filename, page_number)

        if key not in seen:

            seen.add(key)

            sources.append({
                "filename": filename,
                "page": page_number,
            })

    return sources


# ============================================================
# 10. METRIC CARDS
# ============================================================

def render_metrics(metrics):

    cols = st.columns(5)

    values = [
        (
            "RETRIEVAL",
            "YES" if metrics["need_retrieval"] else "NO",
            "Retrieval decision",
        ),
        (
            "DOCUMENTS",
            str(metrics["retrieved"]),
            "Retrieved chunks",
        ),
        (
            "RELEVANT",
            str(metrics["relevant"]),
            "Relevant chunks",
        ),
        (
            "ISSUP",
            metrics["issup"].replace("_", " ").upper(),
            "Grounding verification",
        ),
        (
            "ISUSE",
            metrics["isuse"].replace("_", " ").upper(),
            "Usefulness verification",
        ),
    ]

    for col, (label, value, note) in zip(cols, values):

        with col:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# 11. SOURCES PANEL
# ============================================================

def render_sources(sources):

    if not sources:

        st.info("No document sources were used for this response.")

        return

    for source in sources:

        page = (
            f"Page {source['page']}"
            if source["page"] is not None
            else "Page unavailable"
        )

        st.markdown(
            f"""
            <div class="source-card">
                <div style="font-size:20px;">📄</div>
                <div style="color:#f8fafc;font-weight:700;">
                    {source['filename']}
                </div>
                <div style="color:#a5b4fc;font-size:12px;">
                    {page}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# 12. EXECUTION TRACE PANEL
# ============================================================

def render_trace(trace):

    if not trace:

        st.info("No execution trace available.")

        return

    st.caption(
        f"{len(trace)} actual LangGraph node updates recorded."
    )

    for index, step in enumerate(trace, 1):

        st.markdown(
            f"""
            <div class="trace-card">
                <div class="trace-node">
                    STEP {index:02d} &nbsp; / &nbsp;
                    {step['node'].replace('_', ' ').upper()}
                </div>
                <div class="trace-detail">
                    {step['details']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# 13. DISPLAY CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            metrics = message.get("metrics")

            if metrics:

                st.markdown("#### Workflow Overview")

                render_metrics(metrics)

            sources_tab, trace_tab = st.tabs([
                "📚 Sources",
                "⚡ Execution Trace",
            ])

            with sources_tab:
                render_sources(message.get("sources", []))

            with trace_tab:
                render_trace(message.get("trace", []))


# ============================================================
# 14. CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask anything about your company documents..."
)


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.status(
            "Running Self-RAG workflow...",
            expanded=True,
        ) as status:

            try:

                result, trace = run_rag(question)

                status.update(
                    label="Self-RAG workflow completed",
                    state="complete",
                    expanded=False,
                )

            except Exception as error:

                status.update(
                    label="Workflow failed",
                    state="error",
                    expanded=True,
                )

                st.exception(error)

                st.stop()

        answer = result.get(
            "answer",
            "No answer found.",
        )

        sources = []

        if result.get("context"):

            sources = extract_sources(
                result.get("relevant_docs", [])
            )

        metrics = {
            "need_retrieval": result.get("need_retrieval", False),
            "retrieved": len(result.get("docs", [])),
            "relevant": len(result.get("relevant_docs", [])),
            "issup": result.get("issup", "N/A"),
            "isuse": result.get("isuse", "N/A"),
        }

        st.markdown("### ✨ Answer")

        st.markdown(answer)

        st.divider()

        st.markdown("### 📊 Workflow Analytics")

        render_metrics(metrics)

        st.divider()

        sources_tab, trace_tab = st.tabs([
            "📚 Sources & Evidence",
            "⚡ Live Execution Trace",
        ])

        with sources_tab:

            render_sources(sources)

            if result.get("evidence"):

                st.markdown("#### Verification Evidence")

                for evidence in result["evidence"]:

                    st.markdown(f"- {evidence}")

        with trace_tab:

            render_trace(trace)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "trace": trace,
            "metrics": metrics,
        })


# ============================================================
# 15. EMPTY STATE
# ============================================================

if not st.session_state.messages:

    st.markdown("### Explore your company knowledge")

    st.caption(
        "Try one of these questions to see Self-RAG in action."
    )

    examples = [
        "What are the products listed by Texla?",
        "Can I get my money back if I cancel?",
        "What happens if an employee resigns during probation?",
    ]

    cols = st.columns(3)

    for col, example in zip(cols, examples):

        with col:

            st.markdown(
                f"""
                <div class="nexus-card"
                     style="min-height:120px;">
                    <div style="color:#a5b4fc;font-size:12px;">
                        TRY ASKING
                    </div>
                    <div style="color:#f8fafc;font-weight:600;
                                margin-top:12px;">
                        {example}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
