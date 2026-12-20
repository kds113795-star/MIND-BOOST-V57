import json
import unittest
from copy import deepcopy

from mindboost_v58_topic_router import route_topic
from mindboost_v58_topic_score import WEIGHTS, score_topic


class TestTopics(unittest.TestCase):

    def setUp(self):
        with open("mindboost-v58-candidates.json") as f:
            self.data = json.load(f)
        self.candidate = self.data["candidates"][0]

    def test_candidates(self):
        self.assertTrue(self.data["candidates"])

    def test_routing(self):
        original = deepcopy(self.candidate)
        result = route_topic(self.candidate)
        self.assertEqual(result["account"], original["account_hint"])
        self.assertEqual(self.candidate, original)

    def test_production_protection(self):
        result = route_topic(self.candidate)
        self.assertIs(result["production_allowed"], False)
        self.assertIs(result["human_approval_required"], True)

    def test_invalid_account(self):
        with self.assertRaises(ValueError):
            route_topic(dict(self.candidate, account_hint="INVALID"))

    def test_invalid_title(self):
        with self.assertRaises(ValueError):
            route_topic(dict(self.candidate, title=""))

    def test_invalid_scores(self):
        zero = dict.fromkeys(WEIGHTS, 0)
        for value in [-1, 6, True, 2.5]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    score_topic(dict(zero, curiosite=value))

    def test_missing_scores(self):
        with self.assertRaises(ValueError):
            score_topic({})


    def test_sources_missing(self):
        from mindboost_v58_sources import check_sources
        result = check_sources(dict(self.candidate, sources=[]))
        self.assertEqual(result["source_status"], "SOURCES_A_COMPLETER")
        self.assertIs(result["sources_verified"], False)
        self.assertIs(result["production_allowed"], False)

    def test_known_duplicate(self):
        from mindboost_v58_antidoublons_v2 import check_topic
        status, match = check_topic("Le trou de Kola")
        self.assertEqual(status, "DOUBLON_BLOQUE")
        self.assertEqual(match, "kola")

    def test_score_range(self):
        for note, expected in [(0, 0), (3, 60), (5, 100)]:
            with self.subTest(note=note):
                result = score_topic(dict.fromkeys(WEIGHTS, note))
                self.assertEqual(result["score"], expected)

    def test_priority_protection(self):
        result = score_topic(dict.fromkeys(WEIGHTS, 5))
        self.assertEqual(result["status"], "SUJET_PRIORITAIRE")
        self.assertIs(result["production_allowed"], False)
        self.assertIs(result["human_approval_required"], True)


if __name__ == "__main__":
    unittest.main()
