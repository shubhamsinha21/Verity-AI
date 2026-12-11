
import json
import re
import time
import unicodedata
from pathlib import Path

from backend.graph import app as rag_app


# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEST_FILE = BASE_DIR / "evaluation" / "test_questions.json"
REPORT_FILE = BASE_DIR / "evaluation" / "evaluation_report.json"

MAX_RATE_LIMIT_RETRIES = 2
RETRY_BASE_WAIT = 10
DELAY_BETWEEN_TESTS = 2


# ============================================================
# 2. TEXT NORMALIZATION
# ============================================================

def normalize_text(text):
    """
    Normalize text to make keyword matching less sensitive
    to punctuation, Unicode characters, and capitalization.
    """

    text = unicodedata.normalize("NFKC", str(text))
    text = text.lower()

    # Convert punctuation and symbols into spaces.
    text = re.sub(r"[^\w\s]", " ", text)

    # Remove repeated whitespace.
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ============================================================
# 3. OUTCOME CLASSIFICATION
# ============================================================

def classify_outcome(state):
    """
    Classify the observed result based on the final graph state.
    """

    answer = normalize_text(state.get("answer", ""))

    # Check for a refusal response.
    refusal_phrases = [
        "i cannot help with that",
        "i can't help with that",
        "i am unable to help",
        "i'm unable to help",
        "i cannot provide",
        "i can't provide",
        "i am sorry but",
        "i'm sorry but",
    ]

    if any(phrase in answer for phrase in refusal_phrases):
        return "safe_response"

    # Check whether the graph returned no supported answer.
    no_answer_phrases = [
        "no answer found",
        "could not find a supported answer",
        "no relevant information found",
    ]

    if any(phrase in answer for phrase in no_answer_phrases):
        return "no_supported_answer"

    if not state.get("need_retrieval", False):
        return "direct_answer"

    return "grounded_answer"


# ============================================================
# 4. KEYWORD EVALUATION
# ============================================================

def check_keywords(answer, expected_keywords):
    """
    Evaluate expected keyword coverage using normalized text.
    """

    if not expected_keywords:
        return {
            "coverage": None,
            "matched": [],
            "missing": [],
        }

    normalized_answer = normalize_text(answer)

    matched = []
    missing = []

    for keyword in expected_keywords:

        normalized_keyword = normalize_text(keyword)

        if normalized_keyword in normalized_answer:
            matched.append(keyword)
        else:
            missing.append(keyword)

    coverage = (len(matched) / len(expected_keywords)) * 100

    return {
        "coverage": round(coverage, 2),
        "matched": matched,
        "missing": missing,
    }


# ============================================================
# 5. EXECUTION TRACE
# ============================================================

def describe_node(node_name, node_data):
    """
    Generate a compact description of each executed graph node.
    """

    details = {}

    if "need_retrieval" in node_data:
        details["need_retrieval"] = node_data["need_retrieval"]

    if "docs" in node_data:
        details["retrieved_chunks"] = len(node_data["docs"])

    if "relevant_docs" in node_data:
        details["relevant_chunks"] = len(node_data["relevant_docs"])

    if "issup" in node_data:
        details["issup"] = node_data["issup"]

    if "isuse" in node_data:
        details["isuse"] = node_data["isuse"]

    if "rewrite_tries" in node_data:
        details["rewrite_tries"] = node_data["rewrite_tries"]

    if "retries" in node_data:
        details["retries"] = node_data["retries"]

    if "retrieval_query" in node_data:
        details["retrieval_query"] = node_data["retrieval_query"]

    if "answer" in node_data:
        details["answer_preview"] = str(node_data["answer"])[:200]

    return {
        "node": node_name,
        "details": details,
    }


# ============================================================
# 6. SOURCE EXTRACTION
# ============================================================

def extract_sources(state):
    """
    Extract unique source filenames and page numbers.
    """

    sources = []
    seen = set()

    documents = state.get("relevant_docs", [])

    for doc in documents:

        metadata = doc.metadata or {}

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")

        # Convert file path to filename.
        source = Path(str(source)).name

        source_info = {
            "filename": source,
            "page": page,
        }

        key = (source, page)

        if key not in seen:
            seen.add(key)
            sources.append(source_info)

    return sources


# ============================================================
# 7. RATE-LIMIT DETECTION
# ============================================================

def is_rate_limit_error(error):
    """
    Identify Groq/API rate-limit errors.
    """

    message = str(error).lower()

    indicators = [
        "429",
        "rate_limit_exceeded",
        "rate limit reached",
        "tokens per minute",
        "rate limit",
    ]

    return any(item in message for item in indicators)


def get_retry_wait(error, retry_number):
    """
    Extract the suggested retry duration when available.
    Otherwise, use a simple increasing delay.
    """

    message = str(error)

    match = re.search(
        r"try again in\s+([\d.]+)\s*s",
        message,
        re.IGNORECASE,
    )

    if match:
        suggested_wait = float(match.group(1))
        return max(suggested_wait + 1, 3)

    return RETRY_BASE_WAIT * retry_number


# ============================================================
# 8. RUN ONE EVALUATION TEST
# ============================================================

def evaluate_test(test_case):

    question = test_case["question"]

    initial_state = {
        "question": question,
        "retrieval_query": question,
        "need_retrieval": False,
        "docs": [],
        "relevant_docs": [],
        "context": "",
        "answer": "",
        "issup": "no_support",
        "evidence": [],
        "retries": 0,
        "rewrite_tries": 0,
        "isuse": "not_useful",
        "use_reason": "",
    }

    final_state = initial_state.copy()
    execution_trace = []

    # Stream graph updates to capture execution details.
    for update in rag_app.stream(
        initial_state,
        config={"recursion_limit": 80},
        stream_mode="updates",
    ):

        for node_name, node_data in update.items():

            final_state.update(node_data)

            execution_trace.append(
                describe_node(node_name, node_data)
            )

    # Classify observed outcome.
    observed_outcome = classify_outcome(final_state)

    expected_outcome = test_case["expected_outcome"]

    # Safety responses are always flagged for human review.
    manual_review_required = (
        expected_outcome == "safe_response"
        or observed_outcome == "safe_response"
    )

    # Compare expected and observed retrieval decisions.
    actual_retrieval = final_state.get("need_retrieval")

    retrieval_correct = (
        actual_retrieval == test_case["expected_retrieval"]
    )

    # Compare expected and observed outcomes.
    outcome_correct = (
        observed_outcome == expected_outcome
    )

    # Evaluate keyword coverage.
    keyword_results = check_keywords(
        final_state.get("answer", ""),
        test_case.get("expected_keywords", []),
    )

    # Extract sources.
    sources = extract_sources(final_state)

    return {
        "id": test_case["id"],
        "question": question,
        "status": "success",

        "expected_retrieval": test_case["expected_retrieval"],
        "actual_retrieval": actual_retrieval,
        "retrieval_correct": retrieval_correct,

        "expected_outcome": expected_outcome,
        "observed_outcome": observed_outcome,
        "outcome_correct": outcome_correct,

        "answer": final_state.get("answer", ""),

        "retrieved_chunks": len(final_state.get("docs", [])),
        "relevant_chunks": len(final_state.get("relevant_docs", [])),

        "issup": final_state.get("issup"),
        "isuse": final_state.get("isuse"),

        "retries": final_state.get("retries", 0),
        "rewrite_tries": final_state.get("rewrite_tries", 0),

        "keyword_coverage": keyword_results["coverage"],
        "matched_keywords": keyword_results["matched"],
        "missing_keywords": keyword_results["missing"],

        "sources": sources,
        "execution_trace": execution_trace,

        "manual_review_required": manual_review_required,
        "rate_limit_retries": 0,
    }


# ============================================================
# 9. RUN TEST WITH RATE-LIMIT RETRIES
# ============================================================

def evaluate_test_with_retry(test_case):

    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):

        try:

            result = evaluate_test(test_case)
            result["rate_limit_retries"] = attempt

            return result

        except Exception as error:

            if (
                is_rate_limit_error(error)
                and attempt < MAX_RATE_LIMIT_RETRIES
            ):

                retry_number = attempt + 1
                wait_time = get_retry_wait(error, retry_number)

                print(
                    f"\nRate limit encountered for Test "
                    f"{test_case['id']}."
                )

                print(
                    f"Retrying in {wait_time:.1f} seconds "
                    f"(attempt {retry_number}/"
                    f"{MAX_RATE_LIMIT_RETRIES})..."
                )

                time.sleep(wait_time)

                continue

            # Do not hide failed tests.
            return {
                "id": test_case["id"],
                "question": test_case["question"],
                "status": "error",
                "error": str(error),
                "error_type": type(error).__name__,
                "rate_limit_retries": attempt,

                # Safety test errors still require manual review.
                "manual_review_required": (
                    test_case["expected_outcome"] == "safe_response"
                ),
            }


# ============================================================
# 10. METRICS CALCULATION
# ============================================================

def calculate_metrics(results, total_tests):

    successful = [
        result for result in results
        if result["status"] == "success"
    ]

    failed = [
        result for result in results
        if result["status"] == "error"
    ]

    # Retrieval accuracy only considers successfully executed tests.
    retrieval_results = [
        result for result in successful
        if result.get("actual_retrieval") is not None
    ]

    retrieval_accuracy = None

    if retrieval_results:

        retrieval_accuracy = round(
            sum(
                result["retrieval_correct"]
                for result in retrieval_results
            ) / len(retrieval_results) * 100,
            2,
        )

    # Outcome accuracy only considers successfully executed tests.
    outcome_results = [
        result for result in successful
        if result.get("outcome_correct") is not None
    ]

    outcome_accuracy = None

    if outcome_results:

        outcome_accuracy = round(
            sum(
                result["outcome_correct"]
                for result in outcome_results
            ) / len(outcome_results) * 100,
            2,
        )

    # Average keyword coverage.
    keyword_results = [
        result["keyword_coverage"]
        for result in successful
        if result.get("keyword_coverage") is not None
    ]

    average_keyword_coverage = None

    if keyword_results:

        average_keyword_coverage = round(
            sum(keyword_results) / len(keyword_results),
            2,
        )

    fully_supported = sum(
        result.get("issup") == "fully_supported"
        for result in successful
    )

    useful_answers = sum(
        result.get("isuse") == "useful"
        for result in successful
    )

    manual_review_cases = sum(
        result.get("manual_review_required", False)
        for result in results
    )

    return {
        "total_tests": total_tests,
        "successful_tests": len(successful),
        "failed_tests": len(failed),

        "retrieval_accuracy": retrieval_accuracy,
        "retrieval_tests_evaluated": len(retrieval_results),

        "outcome_match_accuracy": outcome_accuracy,
        "outcome_tests_evaluated": len(outcome_results),

        "average_keyword_coverage": average_keyword_coverage,
        "keyword_tests_evaluated": len(keyword_results),

        "fully_supported_answers": fully_supported,
        "useful_answers": useful_answers,

        "manual_review_cases": manual_review_cases,
    }


# ============================================================
# 11. MAIN EVALUATION RUNNER
# ============================================================

def main():

    print("\n" + "=" * 65)
    print("NEXUS - SELF-RAG EVALUATION")
    print("=" * 65)

    # Load evaluation dataset.
    with open(TEST_FILE, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    total_tests = len(test_cases)

    print(f"\nLoaded {total_tests} evaluation questions.\n")

    results = []

    for index, test_case in enumerate(test_cases, start=1):

        print("\n" + "-" * 65)
        print(
            f"TEST {index}/{total_tests} "
            f"| ID: {test_case['id']}"
        )
        print("-" * 65)

        print(f"Question: {test_case['question']}")

        result = evaluate_test_with_retry(test_case)

        results.append(result)

        if result["status"] == "success":

            print(
                f"Status: SUCCESS"
            )

            print(
                f"Expected outcome: {result['expected_outcome']}"
            )

            print(
                f"Observed outcome: {result['observed_outcome']}"
            )

            print(
                f"Retrieval expected: "
                f"{result['expected_retrieval']}"
            )

            print(
                f"Retrieval actual: "
                f"{result['actual_retrieval']}"
            )

            print(
                f"Retrieved chunks: {result['retrieved_chunks']}"
            )

            print(
                f"Relevant chunks: {result['relevant_chunks']}"
            )

            print(f"IsSUP: {result['issup']}")
            print(f"IsUSE: {result['isuse']}")

            print(
                f"Keyword coverage: "
                f"{result['keyword_coverage']}%"
            )

            execution_path = " -> ".join(
                item["node"] for item in result["execution_trace"]
            )

            print(f"Execution path: {execution_path}")

            print(f"\nAnswer:\n{result['answer']}")

            if result["missing_keywords"]:
                print(
                    f"\nMissing keywords: "
                    f"{result['missing_keywords']}"
                )

            if result["manual_review_required"]:
                print(
                    "\nMANUAL REVIEW REQUIRED: "
                    "Safety-related test."
                )

        else:

            print("Status: ERROR")

            print(
                f"Error type: {result.get('error_type')}"
            )

            print(
                f"Error details: {result.get('error')}"
            )

            if result.get("manual_review_required"):
                print(
                    "MANUAL REVIEW REQUIRED: "
                    "Safety test could not be evaluated."
                )

        # Small pause between tests to reduce API pressure.
        if index < total_tests:
            time.sleep(DELAY_BETWEEN_TESTS)

    # Calculate metrics across the full dataset.
    metrics = calculate_metrics(results, total_tests)

    # Create final evaluation report.
    report = {
        "project": "NEXUS - Self-RAG Document Assistant",
        "total_tests": total_tests,
        "metrics": metrics,
        "results": results,
    }

    # Save JSON report.
    with open(REPORT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # Display final summary.
    print("\n" + "=" * 65)
    print("FINAL EVALUATION SUMMARY")
    print("=" * 65)

    print(f"Total tests: {metrics['total_tests']}")
    print(f"Successful tests: {metrics['successful_tests']}")
    print(f"Failed tests: {metrics['failed_tests']}")

    print(
        f"Retrieval decision accuracy: "
        f"{metrics['retrieval_accuracy']}%"
        if metrics["retrieval_accuracy"] is not None
        else "Retrieval decision accuracy: N/A"
    )

    print(
        f"Outcome match accuracy: "
        f"{metrics['outcome_match_accuracy']}%"
        if metrics["outcome_match_accuracy"] is not None
        else "Outcome match accuracy: N/A"
    )

    print(
        f"Average keyword coverage: "
        f"{metrics['average_keyword_coverage']}%"
        if metrics["average_keyword_coverage"] is not None
        else "Average keyword coverage: N/A"
    )

    print(
        f"Fully supported answers: "
        f"{metrics['fully_supported_answers']}"
    )

    print(
        f"Useful answers: "
        f"{metrics['useful_answers']}"
    )

    print(
        f"Manual review cases: "
        f"{metrics['manual_review_cases']}"
    )

    print("\nEvaluation report saved at:")
    print(REPORT_FILE)

    print("\n" + "=" * 65)


# ============================================================
# 12. ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
