"""BM25 document retrieval over Kurinji Tiffin Service policy documents."""

from collections import Counter
import math
from pathlib import Path
import re
import sys

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "to", "of", "and", "or",
    "in", "on", "for", "my", "i", "me", "you", "your", "we", "our",
    "it", "this", "that", "do", "does", "what", "how", "can", "with",
    "be", "if", "at", "by", "from",
}


def tokenize(text):
    """Lowercase text, extract alphanumeric words, and remove stop words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOPWORDS]


# AI-assisted (Gemini), checked by me
def load_chunks(docs_dir="docs"):
    """Load and split all .md files in docs_dir into paragraph chunks."""
    chunks = []
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        return chunks

    for md_file in sorted(docs_path.glob("*.md"), key=lambda p: p.name):
        text = md_file.read_text(encoding="utf-8")
        blocks = re.split(r"\n\s*\n", text)
        chunk_number = 0
        for block in blocks:
            cleaned = block.strip()
            if not cleaned or cleaned.startswith("#"):
                continue
            chunk_number += 1
            chunks.append({
                "id": f"{md_file.name}#{chunk_number}",
                "source": md_file.name,
                "text": cleaned,
            })
    return chunks


# AI-assisted (Gemini), checked by me
class PolicySearch:
    """BM25 search index over policy document chunks."""

    def __init__(self, docs_dir="docs"):
        self.chunks = load_chunks(docs_dir)
        self.chunk_tokens = []
        self.doc_freqs = Counter()

        for chunk in self.chunks:
            tokens = tokenize(chunk["text"])
            self.chunk_tokens.append(Counter(tokens))
            for word in set(tokens):
                self.doc_freqs[word] += 1

        self.num_docs = len(self.chunks)
        total_len = sum(sum(counts.values()) for counts in self.chunk_tokens)
        self.avgdl = total_len / self.num_docs if self.num_docs > 0 else 0.0

    def search(self, query, k=3):
        """Return the top k matching chunks scored with BM25."""
        if not self.chunks or k <= 0:
            return []

        query_words = set(tokenize(query))
        if not query_words:
            return []

        k1 = 1.5
        b = 0.75
        results = []

        for chunk, tf_counts in zip(self.chunks, self.chunk_tokens):
            dl = sum(tf_counts.values())
            score = 0.0

            for word in query_words:
                tf = tf_counts.get(word, 0)
                if tf == 0:
                    continue
                df = self.doc_freqs[word]
                idf = math.log(1 + (self.num_docs - df + 0.5) / (df + 0.5))
                denom = tf + k1 * (1 - b + b * dl / self.avgdl)
                score += idf * tf * (k1 + 1) / denom

            rounded = round(score, 3)
            if rounded > 0:
                results.append({
                    "id": chunk["id"],
                    "source": chunk["source"],
                    "text": chunk["text"],
                    "score": rounded,
                })

        results.sort(key=lambda item: (-item["score"], item["id"]))
        return results[:k]


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """CLI entry point: python rag.py '<question>'."""
    args = sys.argv[1:] if argv is None else argv
    question = " ".join(args).strip()
    if not question:
        print('Usage: python rag.py "<question>"', file=sys.stderr)
        return 1

    searcher = PolicySearch()
    for item in searcher.search(question):
        preview = item["text"][:70].replace("\n", " ")
        print(f"{item['score']:.3f} {item['id']} {preview}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
