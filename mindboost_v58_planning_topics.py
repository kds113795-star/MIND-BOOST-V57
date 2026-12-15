from mindboost_v58_planning import load
from mindboost_v58_antidoublons_v2 import check_topic
from mindboost_v58_antidoublons import normalize

def check_plan_topics(plans):
    registry = load("mindboost-v58-registry.json")

    if len({x["id"] for x in plans}) != len(plans):
        raise ValueError("Identifiants dupliques")

    result = []

    for row in plans:
        item = dict(row)
        title = item.get("title")

        item["production_allowed"] = False
        item["planning_duplicates"] = []

        if not isinstance(title, str) or not normalize(title):
            item["duplicate_status"] = "SUJET_A_RENSEIGNER"
            item["historical_match"] = None
        else:
            status, found = check_topic(title, registry)
            item["duplicate_status"] = status
            item["historical_match"] = found

        result.append(item)

    valid = [
        x for x in result
        if x["duplicate_status"] != "SUJET_A_RENSEIGNER"
    ]

    for i, a in enumerate(valid):
        for b in valid[i+1:]:
            ref_a = {"topics": [{
                "id": a["id"],
                "title": a["title"],
                "aliases": [],
                "blocked": True
            }]}

            ref_b = {"topics": [{
                "id": b["id"],
                "title": b["title"],
                "aliases": [],
                "blocked": True
            }]}

            s1, _ = check_topic(b["title"], ref_a)
            s2, _ = check_topic(a["title"], ref_b)

            if s1 == "DOUBLON_BLOQUE" or s2 == "DOUBLON_BLOQUE":
                status = "DOUBLON_PLANNING"
            elif s1 == "A_VERIFIER" or s2 == "A_VERIFIER":
                status = "SIMILARITE_PLANNING_A_VERIFIER"
            else:
                continue

            a["planning_duplicates"].append({
                "id": b["id"], "status": status
            })
            b["planning_duplicates"].append({
                "id": a["id"], "status": status
            })

    return result
