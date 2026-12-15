import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re

WORD = re.compile(r"[^\W_]+", re.UNICODE)
ARABIC_VARIANTS = str.maketrans({"ي": "ی", "ك": "ک", "ى": "ی", "ـ": ""})


def terms(value):
    return WORD.findall(value.translate(ARABIC_VARIANTS).casefold())


class Search:
    def __init__(self, documents):
        self.documents = documents
        self.postings = defaultdict(dict)
        self.document_terms = {}
        self.frequencies = {}
        self.norms = {}
        for doc_id, doc in enumerate(documents):
            tokens = terms(doc["title"] + " " + doc["content"])
            self.document_terms[doc_id] = tokens
            self.frequencies[doc_id] = Counter(tokens)
            for position, token in enumerate(tokens):
                self.postings[token].setdefault(doc_id, []).append(position)
        for doc_id, frequency in self.frequencies.items():
            self.norms[doc_id] = math.sqrt(sum(self.weight(token, count) ** 2
                                              for token, count in frequency.items()))

    def weight(self, token, count):
        inverse = math.log((len(self.documents) + 1) / (len(self.postings[token]) + 1)) + 1
        return count * inverse

    def candidates(self, query, phrase=False, champion_limit=None):
        sets = []
        for token in query:
            positions = self.postings[token]
            ordered = sorted(positions, key=lambda doc_id: (-len(positions[doc_id]), doc_id))
            sets.append(set(ordered[:champion_limit]) if champion_limit else set(ordered))
        if not sets:
            return set()
        if phrase:
            shared = set.intersection(*sets)
            return {doc_id for doc_id in shared
                    if any(self.document_terms[doc_id][i:i + len(query)] == query
                           for i in self.postings[query[0]][doc_id])}
        return set.union(*sets)

    def ranked(self, text, method, phrase=False, champion_limit=None):
        query = terms(text)
        query_counts = Counter(query)
        query_weights = {token: self.weight(token, count) for token, count in query_counts.items()}
        query_norm = math.sqrt(sum(weight ** 2 for weight in query_weights.values()))
        scores = []
        for doc_id in self.candidates(query, phrase, champion_limit):
            frequency = self.frequencies[doc_id]
            if method == "jaccard":
                score = len(frequency.keys() & query_counts.keys()) / len(frequency.keys() | query_counts.keys())
            else:
                numerator = sum(weight * self.weight(token, frequency[token])
                                for token, weight in query_weights.items())
                score = numerator / (query_norm * self.norms[doc_id])
            scores.append((score, doc_id))
        return sorted(scores, key=lambda item: (-item[0], item[1]))


def main():
    parser = argparse.ArgumentParser(description="Search a JSON collection of Persian articles.")
    parser.add_argument("query")
    parser.add_argument("--data", type=Path, default=Path(__file__).parent / "examples/news.json")
    parser.add_argument("--method", choices=("cosine", "jaccard"), default="cosine")
    parser.add_argument("--phrase", action="store_true")
    parser.add_argument("--champions", type=int, metavar="N")
    args = parser.parse_args()
    if args.champions is not None and args.champions < 1:
        parser.error("--champions must be positive")
    documents = json.loads(args.data.read_text(encoding="utf-8"))
    search = Search(documents)
    for score, doc_id in search.ranked(args.query, args.method, args.phrase, args.champions):
        print(f"{score:.3f}  {documents[doc_id]['title']}")


if __name__ == "__main__":
    main()
