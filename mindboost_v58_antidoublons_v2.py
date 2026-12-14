import json
from mindboost_v58_antidoublons import (
    check_topic as check_v1,
    normalize,
    REGISTRY
)

STOPWORDS = set("""
le la les un une des du de d
au aux a et en dans sur par
pour avec ce ces cette c est
qui que quoi comment pourquoi
il elle ils elles son sa ses
""".split())

def keywords(text):
    return set(normalize(text).split()) - STOPWORDS

def check_topic(title, registry=None):
    if registry is None:
        registry = json.loads(
            REGISTRY.read_text(encoding="utf-8")
        )

    result = check_v1(title, registry)

    if result[0] != "AUCUN_DOUBLON_DETECTE":
        return result

    query = keywords(title)
    candidates = []

    for topic in registry["topics"]:
        names = [topic["title"]] + topic.get("aliases", [])

        for name in names:
            ref = keywords(name)

            if len(ref) >= 2 and ref <= query:
                candidates.append(
                    (len(ref), topic["id"])
                )

    if candidates:
        candidates.sort(reverse=True)
        return "A_VERIFIER", candidates[0][1]

    return result
