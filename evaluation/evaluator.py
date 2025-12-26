import json
import requests
from pathlib import Path
from typing import Dict, List
import time


class RAGEvaluator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results = []

    def upload_document(self, file_path: str) -> Dict:
        with open(file_path, "rb") as f:
            files = {"file": (Path(file_path).name, f)}
            response = requests.post(f"{self.base_url}/api/upload", files=files)
        return response.json()

    def ask_question(self, document_hash: str, question: str, session_id: str = None) -> Dict:
        payload = {
            "document_hash": document_hash,
            "question": question,
            "session_id": session_id
        }
        response = requests.post(f"{self.base_url}/api/chat", json=payload)
        return response.json()

    def evaluate_response(self, response: Dict, test_case: Dict) -> Dict:
        answer = response.get("answer", "").lower()
        expected_contains = test_case.get("expected_contains", [])

        matches = sum(1 for term in expected_contains if term.lower() in answer)
        total = len(expected_contains)

        if total == 0:
            score = "N/A"
        elif matches == total:
            score = "PASS"
        elif matches > 0:
            score = "PARTIAL"
        else:
            score = "FAIL"

        return {
            "test_id": test_case["id"],
            "question": test_case["question"],
            "type": test_case["type"],
            "expected_behavior": test_case["expected_behavior"],
            "actual_answer": response.get("answer", "")[:500],
            "score": score,
            "matched_terms": f"{matches}/{total}"
        }

    def run_evaluation(self, document_path: str, test_file: str) -> List[Dict]:
        print(f"Uploading document: {document_path}")
        upload_result = self.upload_document(document_path)

        if not upload_result.get("success"):
            print(f"Upload failed: {upload_result.get('error')}")
            return []

        document_hash = upload_result["document_hash"]
        print(f"Document uploaded. Hash: {document_hash}")

        with open(test_file, "r") as f:
            test_data = json.load(f)

        test_cases = test_data["test_cases"]
        results = []
        session_id = f"eval_{int(time.time())}"

        for test_case in test_cases:
            print(f"\nRunning test {test_case['id']}: {test_case['type']}")
            response = self.ask_question(document_hash, test_case["question"], session_id)

            if response.get("success"):
                result = self.evaluate_response(response, test_case)
                results.append(result)
                print(f"  Score: {result['score']} ({result['matched_terms']} terms matched)")
            else:
                results.append({
                    "test_id": test_case["id"],
                    "question": test_case["question"],
                    "type": test_case["type"],
                    "score": "ERROR",
                    "error": response.get("error")
                })
                print(f"  Error: {response.get('error')}")

        self.results = results
        return results

    def generate_report(self, output_path: str = None) -> str:
        if not self.results:
            return "No results to report"

        report_lines = [
            "# RAG Evaluation Report",
            "",
            "## Summary",
            ""
        ]

        scores = {"PASS": 0, "PARTIAL": 0, "FAIL": 0, "ERROR": 0, "N/A": 0}
        for result in self.results:
            scores[result["score"]] = scores.get(result["score"], 0) + 1

        total = len(self.results)
        report_lines.append(f"- Total Tests: {total}")
        report_lines.append(f"- Passed: {scores['PASS']} ({scores['PASS']/total*100:.1f}%)")
        report_lines.append(f"- Partial: {scores['PARTIAL']} ({scores['PARTIAL']/total*100:.1f}%)")
        report_lines.append(f"- Failed: {scores['FAIL']} ({scores['FAIL']/total*100:.1f}%)")
        report_lines.append(f"- Errors: {scores['ERROR']}")
        report_lines.append("")
        report_lines.append("## Detailed Results")
        report_lines.append("")

        for result in self.results:
            icon = {"PASS": "PASS", "PARTIAL": "PARTIAL", "FAIL": "FAIL", "ERROR": "ERROR"}.get(result["score"], "N/A")
            report_lines.append(f"### Test {result['test_id']}: {result['type'].upper()}")
            report_lines.append(f"**Score:** {icon}")
            report_lines.append(f"**Question:** {result['question']}")
            if "expected_behavior" in result:
                report_lines.append(f"**Expected:** {result['expected_behavior']}")
            if "actual_answer" in result:
                report_lines.append(f"**Answer:** {result['actual_answer'][:300]}...")
            if "matched_terms" in result:
                report_lines.append(f"**Matched Terms:** {result['matched_terms']}")
            report_lines.append("")

        report = "\n".join(report_lines)

        if output_path:
            with open(output_path, "w") as f:
                f.write(report)
            print(f"Report saved to {output_path}")

        return report


def main():
    evaluator = RAGEvaluator()

    base_dir = Path(__file__).parent.parent
    sample_doc = base_dir / "sample_docs" / "refund_policy.txt"
    test_file = base_dir / "evaluation" / "test_questions.json"
    results_file = base_dir / "evaluation" / "results.md"

    if not sample_doc.exists():
        print(f"Sample document not found: {sample_doc}")
        return

    results = evaluator.run_evaluation(str(sample_doc), str(test_file))
    report = evaluator.generate_report(str(results_file))

    print("\n" + "=" * 50)
    print(report)


if __name__ == "__main__":
    main()
