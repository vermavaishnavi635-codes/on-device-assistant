"""Summarise marked result sheets: python score.py results_before.csv results_after.csv"""
import csv, sys

for path in sys.argv[1:]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if any(r[c].strip() not in ("0", "1") for r in rows for c in ("correct_1_or_0", "made_up_1_or_0")):
        sys.exit(f"{path}: mark every row with 1 or 0 first.")
    n = len(rows)
    print(f"\n{path} ({n} questions)")
    for level in sorted({r["level"] for r in rows}):
        group = [r for r in rows if r["level"] == level]
        print(f"  {level} accuracy: {sum(int(r['correct_1_or_0']) for r in group)}/{len(group)}")
    print(f"  overall accuracy: {100 * sum(int(r['correct_1_or_0']) for r in rows) / n:.0f}%")
    print(f"  made something up: {100 * sum(int(r['made_up_1_or_0']) for r in rows) / n:.0f}%")
    print(f"  average response: {sum(float(r['seconds']) for r in rows) / n:.2f} s")
    print(f"  model memory: {max(int(r['model_memory_mb']) for r in rows)} MB")
