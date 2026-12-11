# Verity AI — Self-RAG Document Assistant

An AI-powered document assistant built using **LangGraph, Retrieval-Augmented Generation (RAG), FAISS, and Groq LLMs**.

Verity AI demonstrates a Self-RAG-inspired architecture that goes beyond basic document retrieval by evaluating document relevance, verifying answer support, assessing answer usefulness, and rewriting queries when necessary.

The project is an AI engineering concept showcase focused on building observable, evidence-grounded document question-answering workflows.

---

## Application Preview

![Verity AI Application UI](images/UI.png)

![Verity AI Analytics UI](images/Analytics-UI.png)

Verity AI provides an interactive interface for asking questions about company documents while making the underlying retrieval and evaluation workflow visible.

---

## Why Not Just Simple RAG?

Traditional RAG retrieves relevant document chunks and passes them to an LLM to generate an answer. However, retrieved information may not always be relevant or sufficient to support the generated response.

![Limitations of Simple RAG](images/problem-simple-rag.png)

Verity AI addresses these limitations through additional evaluation stages inspired by the Self-RAG approach.

## Self-RAG Architecture

![Self-RAG Architecture](images/self-rag-architecture.png)

The workflow introduces multiple evaluation stages:

- **Retrieval Decision:** Determines whether a question requires document retrieval.
- **Document Relevance:** Evaluates whether retrieved chunks are relevant to the question.
- **Answer Generation:** Generates responses using relevant document context.
- **IsSUP — Support Evaluation:** Checks whether the generated answer is supported by retrieved evidence.
- **IsUSE — Usefulness Evaluation:** Evaluates whether the answer addresses the user's question.
- **Query Rewriting:** Reformulates retrieval queries when the retrieved information is insufficient.
- **Retry Management:** Controls repeated retrieval and answer-generation attempts.

The workflow is orchestrated using LangGraph.

## LangGraph Execution Graph

![Verity AI LangGraph Execution Graph](images/self-rag.png)

The graph illustrates the nodes and conditional transitions responsible for retrieval, relevance evaluation, answer generation, verification, revision, and query rewriting.

---

## Key Features

### 1. Document Ingestion
- Loads PDF documents from the `documents/` directory.
- Splits documents into smaller chunks.
- Preserves source metadata for document references.
- Generates vector embeddings for semantic retrieval.

### 2. Semantic Retrieval
- Uses Hugging Face sentence-transformer embeddings.
- Stores document vectors in FAISS.
- Retrieves the top 4 relevant chunks for a query.

### 3. Self-RAG Evaluation Workflow
- Retrieval decision.
- Document relevance evaluation.
- Answer support verification (IsSUP).
- Answer usefulness evaluation (IsUSE).
- Query rewriting and bounded retries.

### 4. Execution Observability

The Streamlit interface provides visibility into the retrieval and generation process, including:
- Retrieval decisions.
- Retrieved and relevant chunks.
- IsSUP and IsUSE results.
- Retry and query-rewriting information.
- Source document references.

### 5. Evaluation Pipeline

Includes a sample evaluation dataset covering:
- Grounded document-based questions.
- Questions without supporting document evidence.
- General knowledge questions.
- Safety-related questions.

The evaluation runner records execution outcomes, retrieval accuracy, keyword coverage, answer classifications, and execution traces.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Groq — `openai/gpt-oss-120b` |
| Orchestration | LangGraph |
| LLM Integration | LangChain |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector Database | FAISS |
| PDF Processing | PyPDF |
| Environment Configuration | python-dotenv |

---

## Project Structure

```text
Verity-AI/
│
├── backend/
│   ├── config.py
│   ├── state.py
│   ├── prompts.py
│   ├── document_processor.py
│   ├── retrieval.py
│   ├── nodes.py
│   └── graph.py
│
├── documents/
│   ├── Texla_Company_Policies.pdf
│   ├── Texla_Company_Profile.pdf
│   └── Texla_Product_and_Pricing.pdf
│
├── evaluation/
│   ├── test_questions.json
│   ├── run_evaluation.py
│   └── evaluation_report.json
│
├── images/
│   ├── UI.png
│   ├── problem-simple-rag.png
│   ├── self-rag-architecture.png
│   └── self-rag.png
│
├── app.py
├── test_backend.py
├── test_graph.py
├── test_nodes.py
├── test_prompts.py
│
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10 or later (use the version specified in `.python-version`).
- A Groq API key.
- Git.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_PROJECT_DIRECTORY
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

**Or**

```bash
uv venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Or**

```bash
uv add -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your actual `.env` file or expose your API key.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Running Evaluation

Verity AI includes a sample evaluation dataset and an evaluation runner.

Run:

```bash
python -m evaluation.run_evaluation
```

The runner evaluates the configured test questions and generates:

```text
evaluation/evaluation_report.json
```

The report includes:
- Total and successful tests.
- Retrieval decision accuracy.
- Outcome match accuracy.
- Keyword coverage.
- IsSUP and IsUSE results.
- Execution traces.
- Failed tests and manual-review cases.

Evaluation results are based on the included sample dataset and are not a benchmark of production-level reliability.

---

## Running Smoke Tests

The repository also contains individual module-level checks:

```bash
python test_backend.py
python test_graph.py
python test_nodes.py
python test_prompts.py
```

These scripts check backend loading, graph initialization, node imports, and prompt/LLM initialization respectively.

---

## Current Scope and Limitations

Verity AI is a **concept showcase**, not a production-ready document management platform.

Current limitations:

- PDF ingestion is supported through the `documents/` directory.
- Documents are not uploaded directly through the Streamlit interface.
- The vector store is constructed from the configured local PDF collection.
- The sample evaluation dataset is intentionally small.
- LLM responses and evaluation results can vary between runs.
- API rate limits and model availability can affect execution.

To include additional PDFs, place them in the `documents/` directory and restart the application so the document index can be rebuilt.

---

## What This Project Demonstrates

Verity AI demonstrates practical implementation of:

- LangGraph-based agentic workflows.
- Retrieval-Augmented Generation.
- Semantic search and vector databases.
- LLM-based relevance evaluation.
- Evidence-grounded answer verification.
- Query rewriting and retry orchestration.
- Execution tracing and evaluation.

The focus is on understanding and