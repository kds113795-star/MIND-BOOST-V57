import json
from copy import deepcopy
from pathlib import Path

from mindboost_v58_topic_router import route_topic
from mindboost_v58_topic_score import score_topic
from mindboost_v58_sources import check_sources
from mindboost_v58_antidoublons_v2 import check_topic


def evaluate_candidate(candidate):
    item = deepcopy(candidate)

    item = route_topic(
        item,
        niche=item.get("niche"),
        series_id=item.get("series")
    )

    duplicate_status, match = check_topic(item["title"])
    item["duplicate_status"] = duplicate_status
    item["duplicate_match"] = match

    item = check_sources(item)

    ratings = item.get("ratings")
    item["score"] = None
    item["score_status"] = "NOTATION_A_COMPLETER"

    if ratings is not None:
        result = score_topic(ratings)
        item["score"] = result["score"]
        item["score_status"] = result["status"]

    item["evaluation_status"] = (
        "DOUBLON_BLOQUE"
        if duplicate_status == "DOUBLON_BLOQUE"
        else "A_VALIDER"
    )

    item["sources_verified"] = False
    item["production_allowed"] = False
    item["human_approval_required"] = True

    return item


if __name__ == "__main__":
    path = Path(__file__).with_name(
        "mindboost-v58-candidates.json"
    )
    candidates = json.loads(
        path.read_text(encoding="utf-8")
    )["candidates"]

    for candidate in candidates:
        result = evaluate_candidate(candidate)
        print(
            result["id"],
            result["evaluation_status"],
            result["score"],
            result["source_status"]
        )

    print("V58_TOPIC_ENGINE_OK")
