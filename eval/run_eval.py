import requests
import json
import sys
from typing import List, Dict

API_URL = "http://localhost:8000"

def load_eval_set(filepath: str = "eval/qa_eval_set.json") -> Dict:
    """Load evaluation test cases"""
    with open(filepath, 'r') as f:
        return json.load(f)

def run_single_test(test_case: Dict, document_id: str) -> Dict:
    """Run a single test case"""
    question = test_case["question"]
    
    # Call API
    response = requests.post(
        f"{API_URL}/ask/",
        json={
            "question": question,
            "document_id": document_id,
            "top_k": 5
        }
    )
    
    if response.status_code != 200:
        return {
            "test_id": test_case["id"],
            "question": question,
            "passed": False,
            "error": f"API error: {response.status_code}",
            "score": 0.0
        }
    
    data = response.json()
    answer = data["answer"].lower()
    
    # Check if answer contains expected keywords
    expected = test_case["expected_answer_contains"]
    matches = sum(1 for keyword in expected if keyword.lower() in answer)
    
    # Score: percentage of expected keywords found
    score = matches / len(expected) if expected else 0.0
    passed = score >= 0.5  # Pass if at least 50% of keywords found
    
    return {
        "test_id": test_case["id"],
        "question": question,
        "answer": data["answer"][:200],  # Truncate for display
        "expected_keywords": expected,
        "found_keywords": [kw for kw in expected if kw.lower() in answer],
        "passed": passed,
        "score": score,
        "confidence": data["confidence"],
        "difficulty": test_case["difficulty"]
    }

def run_evaluation(document_id: str) -> Dict:
    """Run full evaluation suite"""
    eval_set = load_eval_set()
    test_cases = eval_set["test_cases"]
    
    results = []
    for test_case in test_cases:
        print(f"Running test {test_case['id']}: {test_case['question']}")
        result = run_single_test(test_case, document_id)
        results.append(result)
        print(f"  {'✓' if result['passed'] else '✗'} Score: {result['score']:.2f}")
    
    # Calculate summary
    total_tests = len(results)
    passed_tests = sum(1 for r in results if r["passed"])
    avg_score = sum(r["score"] for r in results) / total_tests
    
    by_difficulty = {}
    for difficulty in ["easy", "medium", "hard"]:
        difficulty_results = [r for r in results if r["difficulty"] == difficulty]
        if difficulty_results:
            by_difficulty[difficulty] = {
                "total": len(difficulty_results),
                "passed": sum(1 for r in difficulty_results if r["passed"]),
                "avg_score": sum(r["score"] for r in difficulty_results) / len(difficulty_results)
            }
    
    summary = {
        "total_tests": total_tests,
        "passed": passed_tests,
        "failed": total_tests - passed_tests,
        "pass_rate": passed_tests / total_tests,
        "average_score": avg_score,
        "by_difficulty": by_difficulty
    }
    
    return {
        "summary": summary,
        "results": results
    }

def main():
    if len(sys.argv) < 2:
        print("Usage: python eval/run_eval.py <document_id>")
        print("\nFirst, upload a document:")
        print("  curl -X POST http://localhost:8000/ingest/ -F 'files=@contract.pdf'")
        print("\nThen run eval with the returned document_id:")
        print("  python eval/run_eval.py abc-123-def")
        sys.exit(1)
    
    document_id = sys.argv[1]
    
    print(f"\n{'='*60}")
    print(f"Running Q&A Evaluation")
    print(f"Document ID: {document_id}")
    print(f"{'='*60}\n")
    
    eval_results = run_evaluation(document_id)
    
    # Print summary
    summary = eval_results["summary"]
    print(f"\n{'='*60}")
    print(f"EVALUATION SUMMARY")
    print(f"{'='*60}")
    print(f"Total Tests: {summary['total_tests']}")
    print(f"Passed: {summary['passed']} ({summary['pass_rate']*100:.1f}%)")
    print(f"Failed: {summary['failed']}")
    print(f"Average Score: {summary['average_score']:.2f}")
    print(f"\nBy Difficulty:")
    for difficulty, stats in summary['by_difficulty'].items():
        print(f"  {difficulty.capitalize()}: {stats['passed']}/{stats['total']} passed (avg: {stats['avg_score']:.2f})")
    
    # Save results
    output_file = "eval/eval_results.json"
    with open(output_file, 'w') as f:
        json.dump(eval_results, f, indent=2)
    print(f"\nDetailed results saved to: {output_file}")
    
    # One-line summary for README
    print(f"\n📊 ONE-LINE SUMMARY:")
    print(f"Passed {summary['passed']}/{summary['total_tests']} tests ({summary['pass_rate']*100:.1f}%) | Avg Score: {summary['average_score']:.2f}")

if __name__ == "__main__":
    main()
