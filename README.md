# On-device document assistant

Answers questions about one PDF and shows the page and passage used. No cloud model or paid API.

## Run it (under 10 minutes; model download depends on your connection)
1. Install Python 3.9+ and [Ollama](https://ollama.com/download).
2. `ollama pull qwen2.5:1.5b`
3. `pip install -r requirements.txt`
4. Download the AICTE AI & Data Science model curriculum and save it as `curriculum.pdf`:
   https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf
5. `python assistant.py curriculum.pdf`

## How it works
The PDF is split into overlapping passages that keep their page number. BM25 keyword search picks
the best three, and the model answers from those only, or replies `NOT IN DOCUMENT`.

## Evaluate
    python evaluate.py curriculum.pdf --out results_before.csv
    python evaluate.py curriculum.pdf --chunk 600 --out results_after.csv
    python score.py results_before.csv results_after.csv

The one change between runs is passage size (1200 to 600 characters).

## Known limits
Keyword search misses paraphrased questions. Tables and scanned pages may not extract cleanly.
