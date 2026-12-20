import json
import unittest
from copy import deepcopy

from mindboost_v58_topic_engine import evaluate_candidate
from mindboost_v58_topic_score import WEIGHTS


class TestTopicEngine(unittest.TestCase):

    def setUp(self):
        with open("mindboost-v58-candidates.json") as f:
            self.candidates = json.load(f)["candidates"]
        self.candidate = self.candidates[0]

    def test_all_candidates(self):
        self.assertTrue(self.candidates)
        for candidate in self.candidates:
            with self.subTest(id=candidate["id"]):
                result = evaluate_candidate(candidate)
                self.assertIs(result["production_allowed"], False)
                self.assertIs(result["human_approval_required"], True)

    def test_immutable_candidate(self):
        original = deepcopy(self.candidate)
        evaluate_candidate(self.candidate)
        self.assertEqual(self.candidate, original)

    def test_missing_data(self):
        result = evaluate_candidate(dict(
            self.candidate, ratings=None, sources=[]
        ))
        self.assertIsNone(result["score"])
        self.assertEqual(result["source_status"], "SOURCES_A_COMPLETER")
        self.assertIs(result["sources_verified"], False)

    def test_priority(self):
        result = evaluate_candidate(dict(
            self.candidate,
            ratings=dict.fromkeys(WEIGHTS, 5),
            production_allowed=True,
            human_approval_required=False
        ))
        self.assertEqual(result["score"], 100)
        self.assertIs(result["production_allowed"], False)
        self.assertIs(result["human_approval_required"], True)

    def test_duplicate_blocked(self):
        result = evaluate_candidate(dict(
            self.candidate,
            title="Le trou de Kola",
            niche=None,
            series=None
        ))
        self.assertEqual(result["evaluation_status"], "DOUBLON_BLOQUE")
        self.assertIs(result["production_allowed"], False)

    def test_invalid_ratings(self):
        with self.assertRaises(ValueError):
            evaluate_candidate(dict(self.candidate, ratings={}))


if __name__ == "__main__":
    unittest.main()
