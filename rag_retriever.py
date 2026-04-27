import json
from pathlib import Path
from typing import List, Dict, Any


class PetCareRetriever:
    def __init__(self, kb_path: str = "data/pet_care_kb.json"):
        self.kb_path = Path(kb_path)
        self.documents = self._load_kb()

    def _load_kb(self) -> List[Dict[str, Any]]:
        with open(self.kb_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        query_words = set(query.lower().split())
        scored_docs = []

        for doc in self.documents:
            searchable_text = (
                " ".join([
                    str(doc.get("category", "")),
                    str(doc.get("title", "")),
                    str(doc.get("content", ""))
                ])
            ).lower()

            score = sum(1 for word in query_words if word in searchable_text)
            if doc.get("category", "").lower() in query.lower():
                score += 2

            if score > 0:
                scored_docs.append((score, doc))

        if not scored_docs:
            fallback = self.documents[:top_k]
            return [
                {
                    **doc,
                    "score": 1,
                    "category": doc.get("category", "general")
                }
                for doc in fallback
            ]

        scored_docs.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                **doc,
                "score": score,
                "category": doc.get("category", "general")
            }
            for score, doc in scored_docs[:top_k]
        ]
