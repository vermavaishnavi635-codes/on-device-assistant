# Evaluation summary

Model qwen2.5:1.5b, BM25 keyword search, 3 passages per question. One change tested: passage size.

| Measure | Before (1200 characters) | After (600 characters) |
|---|---|---|
| Easy | 8/10 | 8/10 |
| Hard | 3/10 | 3/10 |
| Not in document | 5/5 | 5/5 |
| Overall accuracy | 64% | 64% |
| Made something up | 36% | 36% |
| Average response time | 12.3 s | 7.5 s |
| Model memory | 1173 MB | 1173 MB |

Smaller passages did not change accuracy (the same questions failed) but responses were faster.
Q1 time is low in both runs because the warm-up used the same question.
Marking was lenient on Q8 in both runs and on Q19 in the first run.

## Three worst failures (first run)
1. Highest-credit semester: answered VII, correct is III. The expected page was not retrieved. Next: store each semester total as its own passage.
2. Basic vs Engineering Science: right page retrieved, wrong comparison. Next: do comparisons in code, or try a larger model.
3. Applied AI semester: answered III, correct is V. The expected page was not retrieved. Next: add meaning-based search and keep table rows together.
