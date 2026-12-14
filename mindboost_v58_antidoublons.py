import json
import re
import unicodedata
from pathlib import Path
from difflib import SequenceMatcher

REGISTRY = Path(__file__).with_name(
    "mindboost-v58-registry.json"
)

def normalize(text):
    text = text.casefold().replace("π", " pi ")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(
        c for c in text
        if not unicodedata.combining(c)
    )
    return " ".join(
        re.findall(r"[a-z0-9]+", text)
    )

def check_topic(title, registry=None):
    query = normalize(title)
    if not query:
        raise ValueError("Sujet vide")

    if registry is None:
        registry = json.loads(
            REGISTRY.read_text(encoding="utf-8")
        )

    best_score = 0.0
    best_topic = None

    for topic in registry["topics"]:
        names = [topic["title"]] + topic.get("aliases", [])
        for name in names:
            reference = normalize(name)

            if query == reference:
                if topic.get("blocked"):
                    return "DOUBLON_BLOQUE", topic["id"]
                return "A_VERIFIER", topic["id"]

            score = SequenceMatcher(
                None, query, reference
            ).ratio()

            if score > best_score:
                best_score = score
                best_topic = topic["id"]

    if best_score >= 0.84:
        return "A_VERIFIER", best_topic

    return "AUCUN_DOUBLON_DETECTE", None
