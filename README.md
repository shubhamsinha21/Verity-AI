# NEXUS — Self-RAG Document Assistant

An AI-powered document assistant built with **LangGraph, Retrieval-Augmented Generation (RAG), FAISS, and Groq LLMs**.

NEXUS demonstrates a Self-RAG-inspired architecture that goes beyond basic document retrieval by evaluating document relevance, checking answer support, assessing answer usefulness, and rewriting queries when necessary.

The project is designed as an AI engineering concept showcase, demonstrating retrieval orchestration, answer verification, and execution observability.

---

## Overview

Traditional RAG applications retrieve relevant document chunks and pass them directly to an LLM to generate an answer.

NEXUS introduces additional evaluation stages into this workflow:

- **Retrieval Decision:** Determines whether a question requires document retrieval.
- **Document Relevance:** Evaluates whether retrieved chunks are relevant to the question.
- **Answer Generation:** Generates responses using relevant document context.
- **IsSUP — Support Evaluation:** Checks whether the generated answer is supported by retrieved evidence.
- **IsUSE — Usefulness Evaluation:** Evaluates whether the answer addresses the user's question.
- **Query Rewriting:** Reformulates retrieval queries when the retrieved information is insufficient.
- **Retry Management:** Controls repeated retrieval and answer-generation attempts.

The workflow is orchestrated using LangGraph.

## Architecture

```text
                    User Question
                          |
                          v
                  Decide Retrieval
                          |
                 +--------+--------+
                 |                 |
              No Retrieval      Retrieval
                 |                 |
                 v                 v
           Direct Answer       Retrieve Documents
                 |                 |
                 |                 v
                 |          Check Relevance
                 |                 |
                 |          +------+------+
                 |          |             |
                 |       Relevant      Not Relevant
                 |          |             |
                 |          v             v
                 |     Generate       Rewrite Query
                 |      Answer             |
                 |          |              |
                 |          v              |
                 |       IsSUP <-----------+
                 |          |
                 |     +----+----+
                 |     |         |
                 |  Supported  Not Supported
                 |     |         |
                 |     v         v
                 |   IsUSE    Revise Answer
                 |     |         |
                 |     |         +--> IsSUP
                 |     |
                 |  +--+--+
                 |  |     |
                 | Useful Not Useful
                 |  |     |
                 |  v     v
                 | END  Rewrite Query
                 |        |
                 +--------+
                          |
                          v
                     Final Answer
```

*Conceptual overview of the Self-RAG execution workflow.*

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
NEXUS/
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

- Python 3.10 or later (use the version specified in `.python-version` if available).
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

**or**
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

NEXUS includes a sample evaluation dataset and an evaluation runner.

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

NEXUS is a **concept showcase**, not a production-ready document management platform.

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

NEXUS demonstrates practical implementation of:

- LangGraph-based agentic workflows.
- Retrieval-Augmented Generation.
- Semantic search and vector databases.
- LLM-based relevance evaluation.
- Evidence-grounded answer verification.
- Query rewriting and retry orchestration.
- Execution tracing and evaluation.

The focus is on understanding and implementing the internal workflow of a Self-RAG-inspired system rather than simply building a basic chatbot over PDFs.

---

## Author

Developed as an AI engineering portfolio project.
