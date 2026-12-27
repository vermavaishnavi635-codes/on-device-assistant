"""Run all test questions and write a results sheet for manual marking."""
import csv
from assistant import BM25, load_chunks, common_args, answer, call

p = common_args("Run the question set.")
p.add_argument("--questions", default="questions.csv")
p.add_argument("--out", default="results_before.csv")
a = p.parse_args()

with open(a.questions, newline="", encoding="utf-8-sig") as f:
    rows = [r for r in csv.DictReader(f) if r["question"].strip()]
if not rows:
    raise SystemExit("Write your questions in questions.csv first.")

index = BM25(load_chunks(a.pdf, a.chunk))
answer(index, rows[0]["question"], a.model, a.top)   # warm up so model loading is not timed
results = []
for r in rows:
    text, hits, secs = answer(index, r["question"], a.model, a.top)
    mem = max((m["size"] for m in call("/api/ps").get("models", [])), default=0)
    results.append({**r, "model_answer": text, "pages_used": " ".join(str(h["page"]) for h in hits),
                    "seconds": round(secs, 2), "model_memory_mb": round(mem / 1e6),
                    "correct_1_or_0": "", "made_up_1_or_0": ""})
    print(f"{r['id']}: {secs:.1f}s")

with open(a.out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)
print(f"Saved {a.out}. Fill the last two columns, then run: python score.py {a.out}")
