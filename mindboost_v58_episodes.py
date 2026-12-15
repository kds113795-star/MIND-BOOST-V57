from mindboost_v58_planning import load

def number_episodes(plans, last_numbers):
    series = load("mindboost-v58-series.json")
    known = {s["id"]: s for s in series}
    counters = dict(last_numbers)

    for sid, number in counters.items():
        if sid not in known:
            raise ValueError("Serie inconnue")
        if type(number) is not int or number < 0:
            raise ValueError("Numero invalide")

    if len({x["id"] for x in plans}) != len(plans):
        raise ValueError("Identifiants dupliques")

    result = []

    for row in sorted(
        plans,
        key=lambda x: (x["date"], x["time"], x["id"])
    ):
        item = dict(row)
        sid = item.get("series")
        item["episode_number"] = None
        item["production_allowed"] = False

        if sid is None:
            item["episode_status"] = "hors_serie"
        elif sid not in known:
            raise ValueError("Serie inconnue")
        elif known[sid]["account"] != item["account"]:
            raise ValueError("Compte incompatible")
        elif sid not in counters:
            item["episode_status"] = "historique_a_verifier"
        else:
            counters[sid] += 1
            item["episode_number"] = counters[sid]
            item["episode_status"] = "provisoire"

        result.append(item)

    return result
