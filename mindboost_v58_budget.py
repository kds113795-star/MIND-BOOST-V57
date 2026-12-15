from mindboost_v58_planning import load

def valid_cents(value):
    return type(value) is int and value >= 0

def check_budget(plans, month, spent, reserved):
    cfg = load("mindboost-v58-planning.json")
    limit = cfg["monthly_budget_cents"]

    if not all(map(valid_cents, (limit, spent, reserved))):
        raise ValueError("Montant invalide")

    if len({x["id"] for x in plans}) != len(plans):
        raise ValueError("Identifiants dupliques")

    if any(x["date"][:7] != month for x in plans):
        raise ValueError("Mois incompatible")

    remaining = limit - spent - reserved

    result = {
        "limit_cents": limit,
        "remaining_cents": remaining,
        "estimated_cents": None,
        "production_allowed": False,
        "human_approval_required": True
    }

    costs = [
        x.get("estimated_cost_cents")
        for x in plans
    ]

    if not all(map(valid_cents, costs)):
        result["status"] = "COUT_INCONNU"
        return result

    total = sum(costs)
    result["estimated_cents"] = total
    result["remaining_after_cents"] = remaining - total

    if total > remaining:
        result["status"] = "BUDGET_DEPASSE"
    else:
        result["status"] = "BUDGET_OK_A_VALIDER"

    return result
