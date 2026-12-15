import json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent

def load(name):
    return json.loads(
        (ROOT / name).read_text(encoding="utf-8")
    )

def build_plan(day, mode="pilot"):
    if mode not in ("pilot", "max"):
        raise ValueError("Mode invalide")

    day = date.fromisoformat(day)
    cfg = load("mindboost-v58-planning.json")
    niches = load("mindboost-v58-niches.json")
    series = load("mindboost-v58-series.json")

    hours = ["18:30"] if mode == "pilot" else [
        "12:00", "18:30", "20:30"
    ]

    key = mode + "_daily_videos"
    result = []

    for account in cfg["accounts"]:
        if not account["active"]:
            continue

        aid = account["id"]
        count = account[key]
        catalog = niches[aid]

        if not 0 <= count <= min(len(hours), len(catalog)):
            raise ValueError("Quota invalide")

        for i in range(count):
            index = (day.toordinal() * count + i) % len(catalog)
            niche = catalog[index]

            available = [
                s for s in series
                if s["account"] == aid
                and s["niche"] == niche
                and s["active"]
            ]

            selected = (
                available[day.toordinal() % len(available)]
                if available else None
            )

            result.append({
                "id": f"{day}-{aid}-{i+1}",
                "date": day.isoformat(),
                "account": aid,
                "niche": niche,
                "series": selected["id"] if selected else None,
                "time": hours[i],
                "timezone": cfg["timezone"],
                "status": "brouillon",
                "publication": "manual",
                "estimated_cost_cents": None,
                "production_allowed": False
            })

    if len(result) > cfg[key]:
        raise ValueError("Capacite depassee")

    return sorted(
        result,
        key=lambda x: (x["time"], x["account"])
    )
