from mindboost_v58_planning import load
from mindboost_v58_antidoublons import normalize

def route_topic(candidate, niche=None, series_id=None):
    niches = load("mindboost-v58-niches.json")
    series = load("mindboost-v58-series.json")

    item = dict(candidate)
    aid = item["account_hint"]
    title = item["title"]

    if aid not in niches:
        raise ValueError("Compte inconnu")

    if not isinstance(title, str) or not normalize(title):
        raise ValueError("Titre invalide")

    item["account"] = aid
    item["niche"] = None
    item["series"] = None
    item["production_allowed"] = False
    item["human_approval_required"] = True

    if niche is None:
        text = " " + normalize(title) + " "

        matches = [
            n for n in niches[aid]
            if " " + normalize(n) + " " in text
        ]

        if len(matches) != 1:
            if series_id is not None:
                raise ValueError("Niche non determinee")
            item["routing_status"] = "NICHE_A_VERIFIER"
            return item

        niche = matches[0]

    if niche not in niches[aid]:
        raise ValueError("Niche incompatible")

    available = [
        s for s in series
        if s["account"] == aid
        and s["niche"] == niche
        and s["active"]
    ]

    item["niche"] = niche

    if series_id is not None:
        if series_id not in {s["id"] for s in available}:
            raise ValueError("Serie incompatible")

        item["series"] = series_id

    elif len(available) == 1:
        item["series"] = available[0]["id"]

    item["routing_status"] = "ATTRIBUTION_A_VALIDER"

    return item
