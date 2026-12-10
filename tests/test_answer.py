import unittest
from autorag.answer import generate_answer
from autorag.models import RetrievedChunk

class AnswerTests(unittest.TestCase):
    def test_answer_contains_citation_marker(self):
        chunk = RetrievedChunk(7, 2, "battery.md", 0,
            "A battery management system monitors cell voltages and temperatures to keep the battery safe.", 1.25)
        result = generate_answer("What does a battery management system monitor?", [chunk])
        self.assertTrue(result["found_evidence"])
        self.assertIn("[1]", result["answer"])
        self.assertEqual(result["citations"][0]["chunk_id"], 7)

    def test_no_evidence_is_explicit(self):
        result = generate_answer("unrelated question", [])
        self.assertFalse(result["found_evidence"])
        self.assertEqual(result["citations"], [])

if __name__ == "__main__":
    unittest.main()
