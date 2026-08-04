import math
import re
from collections import Counter


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class BM25Retriever:
    def __init__(self, documents: list[dict], k1: float = 1.5, b: float = 0.75):
        self.documents = documents
        self.k1 = k1
        self.b = b
        self.term_frequencies = [Counter(tokenize(item["content"])) for item in documents]
        self.doc_lengths = [sum(counter.values()) for counter in self.term_frequencies]
        self.average_length = (
            sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        )
        self.document_frequency = Counter()

        for counter in self.term_frequencies:
            for term in counter:
                self.document_frequency[term] += 1

    def search(self, query: str, top_k: int = 4) -> list[dict]:
        if not self.documents:
            return []

        query_terms = tokenize(query)
        scored: list[dict] = []
        total_documents = len(self.documents)

        for index, item in enumerate(self.documents):
            score = 0.0
            term_frequency = self.term_frequencies[index]
            document_length = self.doc_lengths[index]

            for term in query_terms:
                frequency = term_frequency.get(term, 0)
                if frequency == 0:
                    continue

                doc_frequency = self.document_frequency[term]
                idf = math.log(
                    1 + (total_documents - doc_frequency + 0.5) / (doc_frequency + 0.5)
                )
                denominator = frequency + self.k1 * (
                    1 - self.b + self.b * document_length / self.average_length
                )
                score += idf * frequency * (self.k1 + 1) / denominator

            if score > 0:
                result = item.copy()
                result["score"] = score
                result["source"] = "bm25"
                scored.append(result)

        return sorted(scored, key=lambda item: item["score"], reverse=True)[:top_k]
