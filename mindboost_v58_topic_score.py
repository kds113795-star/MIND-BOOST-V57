WEIGHTS = {
    "curiosite": 15,
    "originalite": 15,
    "potentiel_visuel": 20,
    "adequation_compte": 20,
    "fiabilite": 20,
    "faisabilite": 10
}

def score_topic(ratings):
    if set(ratings) != set(WEIGHTS):
        raise ValueError("Criteres incomplets ou inconnus")

    for value in ratings.values():
        if type(value) is not int or not 0 <= value <= 5:
            raise ValueError("Note invalide")

    score = sum(
        ratings[key] * weight
        for key, weight in WEIGHTS.items()
    ) // 5

    if ratings["fiabilite"] < 3:
        status = "SOURCES_A_VERIFIER"
    elif score >= 80:
        status = "SUJET_PRIORITAIRE"
    elif score >= 60:
        status = "SUJET_A_AMELIORER"
    else:
        status = "SUJET_NON_PRIORITAIRE"

    return {
        "score": score,
        "max_score": 100,
        "status": status,
        "sources_verified": False,
        "production_allowed": False,
        "human_approval_required": True
    }
