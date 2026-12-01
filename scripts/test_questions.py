"""
Runs 10 sample employee questions through the RAG pipeline and saves the
answers, the source policy file and whether the expected file was cited.

Run from the project folder:  python scripts/test_questions.py
Output: test_results.md
"""
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rag_engine as rag  # noqa: E402

# (question, expected source file or None if not in the policies,
#  key fact expected in the answer - a regular expression, case-insensitive)
TESTS = [
    ("How many casual leaves do I get in a year?", "Leave_Policy.pdf", "12"),
    ("Do I need a medical certificate for 3 days of sick leave?", "Leave_Policy.pdf",
     r"\byes\b|(?<!not )(?<!n't )need a medical certificate"),
    ("How much earned leave can I carry forward?", "Leave_Policy.pdf", "30"),
    ("What is the hotel limit for a Band B employee in Mumbai?", "Travel_Policy.pdf", "6,000"),
    ("What is the daily allowance for international travel?", "Travel_Policy.pdf", "60"),
    ("How much is paid per km if I use my own car?", "Travel_Policy.pdf", "12"),
    ("What is the deadline to submit an expense claim?", "Reimbursement_Policy.pdf", "30 days"),
    ("What is the limit for certification course reimbursement?", "Reimbursement_Policy.pdf", "50,000"),
    ("How many days can I work from home per week?", "Work_From_Home_Policy.pdf", "2 days"),
    ("What is the company's dress code on Fridays?", None, "could not find"),
]


def main():
    if not rag.indexed_files():
        rag.build_index(rebuild=True)

    lines = ["# Test results - Company Policy Assistant", "",
             f"Model: {rag.DEFAULT_LLM} · Embeddings: {rag.EMBED_MODEL} · Top-k: {rag.TOP_K}", "",
             "| # | Question | Answer | Source shown | Expected source | Source OK | Answer OK | Time (s) |",
             "|---|---|---|---|---|---|---|---|"]
    correct = good = 0
    for i, (q, expected, fact) in enumerate(TESTS, start=1):
        t0 = time.time()
        res = rag.ask(q)
        secs = time.time() - t0
        shown = ", ".join(f"{f} p.{p}" for f, p in res["sources"]) or "Not found"
        files = {f for f, _ in res["sources"]}
        ok = (expected in files) if expected else (not files)
        correct += ok
        fact_ok = re.search(fact, res["answer"], flags=re.IGNORECASE) is not None
        good += fact_ok
        answer = res["answer"].replace("\n", " ").replace("|", "/")
        lines.append(f"| {i} | {q} | {answer} | {shown} | {expected or 'Not found'} | "
                     f"{'Yes' if ok else 'No'} | {'Yes' if fact_ok else 'No'} | {secs:.1f} |")
        print(f"[{i}/{len(TESTS)}] source {'OK ' if ok else 'BAD'} answer {'OK ' if fact_ok else 'BAD'} {q}\n      -> {answer[:150]}\n      -> {shown}")

    lines += ["", f"**Correct source shown: {correct}/{len(TESTS)} · Correct answer: {good}/{len(TESTS)}**"]
    out = Path(__file__).resolve().parent.parent / "test_results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nCorrect source: {correct}/{len(TESTS)} · Correct answer: {good}/{len(TESTS)}  ->  saved {out.name}")


if __name__ == "__main__":
    main()
