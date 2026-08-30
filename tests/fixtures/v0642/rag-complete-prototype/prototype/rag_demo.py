"""Deterministic acceptance fixture for an end-to-end RAG learning surface."""

from __future__ import annotations

import math
import re
from collections import Counter


DOCUMENTS = [
    "Runtime verification checks whether an example actually runs.",
    "A teaching example can be ephemeral when it has no reuse value.",
]


def load() -> list[str]:
    return DOCUMENTS.copy()


def split(documents: list[str]) -> list[str]:
    return [sentence for document in documents for sentence in document.split(". ")]


def embed(text: str) -> Counter[str]:
    return Counter(re.findall(r"[a-z]+", text.lower()))


def similarity(left: Counter[str], right: Counter[str]) -> float:
    common = set(left) & set(right)
    dot = sum(left[word] * right[word] for word in common)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0


def build_store(chunks: list[str]) -> list[tuple[str, Counter[str]]]:
    return [(chunk, embed(chunk)) for chunk in chunks]


def retrieve(query: str, store: list[tuple[str, Counter[str]]]) -> str:
    query_vector = embed(query)
    return max(store, key=lambda item: similarity(query_vector, item[1]))[0]


def build_prompt(query: str, context: str) -> str:
    return f"Context: {context}\nQuestion: {query}"


def answer(prompt: str) -> str:
    context = prompt.splitlines()[0].removeprefix("Context: ")
    return f"Grounded answer: {context}"


def main() -> None:
    query = "Must a teaching example be durable?"
    chunks = split(load())
    store = build_store(chunks)
    context = retrieve(query, store)
    prompt = build_prompt(query, context)
    print("Retrieved:", context)
    print(answer(prompt))


if __name__ == "__main__":
    main()
