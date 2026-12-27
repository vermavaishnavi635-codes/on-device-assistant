"""Offline question answering over one PDF: BM25 retrieval + a small local model via Ollama."""
import argparse, json, math, re, sys, time, urllib.request
from collections import Counter
from pypdf import PdfReader

OLLAMA = "http://localhost:11434"
REFUSAL = "NOT IN DOCUMENT"
STOP = set("a an and are as at be by for from how in is it of on or the this to was what which who with does do".split())

def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def load_chunks(pdf, size):
    """Split each page into overlapping pieces, so every piece keeps its page number."""
    reader = PdfReader(pdf)
    if len(reader.pages) < 40:
        print(f"Warning: {pdf} has {len(reader.pages)} pages; the brief asks for 40 or more.", file=sys.stderr)
    chunks = []
    for page_no, page in enumerate(reader.pages, 1):
        text = " ".join((page.extract_text() or "").split())
        step = size - size // 5          # 20% overlap
        for start in range(0, len(text), step):
            chunks.append({"page": page_no, "text": text[start:start + size]})
            if start + size >= len(text):
                break
    if not chunks:
        sys.exit("No text found. The PDF may be a scan.")
    return chunks

class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.tf = [Counter(tokens(c["text"])) for c in chunks]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.len) / len(self.len) or 1
        df = Counter(w for t in self.tf for w in t)
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, question, top):
        scores = []
        for i, t in enumerate(self.tf):
            norm = self.k1 * (1 - self.b + self.b * self.len[i] / self.avg)
            s = sum(self.idf.get(w, 0) * t[w] * (self.k1 + 1) / (t[w] + norm)
                    for w in set(tokens(question)) if w in t)
            if s:
                scores.append((s, i))
        return [self.chunks[i] for _, i in sorted(scores, reverse=True)[:top]]

def call(path, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(OLLAMA + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)

def answer(index, question, model, top):
    start = time.time()
    hits = index.search(question, top)
    if not hits:
        return REFUSAL, [], time.time() - start
    context = "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits)
    prompt = ("Answer the question using only the passages below. Be brief and give the page number. "
              f"If the passages do not contain the answer, reply exactly: {REFUSAL}\n\n"
              f"{context}\n\nQuestion: {question}\nAnswer:")
    out = call("/api/generate", {"model": model, "prompt": prompt, "stream": False,
                                 "options": {"temperature": 0, "num_ctx": 4096}})
    return out["response"].strip(), hits, time.time() - start

def common_args(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("pdf")
    p.add_argument("--model", default="qwen2.5:1.5b")
    p.add_argument("--chunk", type=int, default=1200, help="characters per passage")
    p.add_argument("--top", type=int, default=3, help="passages given to the model")
    return p

if __name__ == "__main__":
    a = common_args("Ask questions about a PDF, fully on this laptop.").parse_args()
    index = BM25(load_chunks(a.pdf, a.chunk))
    print(f"Ready: {len(index.chunks)} passages. Empty line to quit.")
    while q := input("\nQuestion: ").strip():
        text, hits, secs = answer(index, q, a.model, a.top)
        print(f"\n{text}\n\n({secs:.1f}s) Passages used:")
        for h in hits:
            print(f"  page {h['page']}: {h['text'][:250]}...")
