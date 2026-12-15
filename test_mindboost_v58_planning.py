from datetime import date, timedelta
from mindboost_v58_planning import build_plan, load
from mindboost_v58_episodes import number_episodes
from mindboost_v58_budget import check_budget
from mindboost_v58_planning_topics import check_plan_topics
from mindboost_v58_antidoublons_v2 import check_topic
from mindboost_v58_antidoublons import check_topic as old

def run_tests():
    niches = load("mindboost-v58-niches.json")
    series = {
        s["id"]: s
        for s in load("mindboost-v58-series.json")
    }

    for mode, quota in (("pilot", 4), ("max", 12)):
        rows = []
        coverage = {a: set() for a in niches}

        for i in range(31):
            day = (
                date(2026, 12, 1) + timedelta(days=i)
            ).isoformat()

            plan = build_plan(day, mode)

            assert len(plan) == quota
            assert plan == build_plan(day, mode)

            for aid in niches:
                account_rows = [
                    x for x in plan
                    if x["account"] == aid
                ]
                assert len(account_rows) == quota // 4
                assert len({
                    x["niche"] for x in account_rows
                }) == quota // 4

            for x in plan:
                coverage[x["account"]].add(x["niche"])

                assert x["production_allowed"] is False
                assert x["publication"] == "manual"

                if x["series"] is not None:
                    s = series[x["series"]]
                    assert s["account"] == x["account"]
                    assert s["niche"] == x["niche"]
                    assert s["active"]

            rows.extend(plan)

        assert len(rows) == quota * 31
        assert len({x["id"] for x in rows}) == len(rows)

        assert all(
            coverage[a] == set(niches[a])
            for a in niches
        )

        print("SIMULATION_31_JOURS_OK", mode, len(rows))
        print("ROTATION_35_NICHES_OK", mode)

    print("COHERENCE_SERIES_OK")
    print("IDENTIFIANTS_UNIQUES_OK")

    registry = load("mindboost-v58-registry.json")
    count = 0

    for topic in registry["topics"]:
        for title in [topic["title"]] + topic.get("aliases", []):
            assert check_topic(title, registry) == old(title, registry)
            count += 1

    print("NON_REGRESSION_HISTORIQUE_OK", count)

    rows = build_plan("2026-12-16", "pilot")
    rows = number_episodes(rows, {})

    assert all(
        x["episode_number"] is None
        for x in rows
    )
    print("HISTORIQUE_EPISODES_PROTEGE_OK")

    assert check_budget(
        rows, "2026-12", 0, 0
    )["status"] == "COUT_INCONNU"

    for x in rows:
        x["estimated_cost_cents"] = 25

    budget = check_budget(
        rows, "2026-12", 9000, 2000
    )

    assert budget["status"] == "BUDGET_OK_A_VALIDER"
    assert budget["remaining_after_cents"] == 3900
    assert budget["production_allowed"] is False

    assert check_budget(
        rows, "2026-12", 14950, 0
    )["status"] == "BUDGET_DEPASSE"

    print("INTEGRATION_BUDGET_OK")

    titles = [
        "Le trou de Kola",
        "Comment fonctionne le GPS grace a Einstein",
        "La migration des papillons",
        "La migration des papillons"
    ]

    for row, title in zip(rows, titles):
        row["title"] = title

    checked = check_plan_topics(rows)

    assert checked[0]["duplicate_status"] == "DOUBLON_BLOQUE"
    assert checked[1]["duplicate_status"] == "A_VERIFIER"

    assert all(
        x["planning_duplicates"]
        for x in checked[2:]
    )

    print("INTEGRATION_ANTI_DOUBLONS_OK")

    assert all(
        x["production_allowed"] is False
        for x in checked
    )

    print("PROTECTION_GLOBALE_OK")
    print("V58_PLANNING_TESTS_COMPLETS_OK")

if __name__ == "__main__":
    run_tests()
