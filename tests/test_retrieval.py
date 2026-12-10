import tempfile
import unittest
from pathlib import Path
from autorag.storage import SQLiteStore
from autorag.retrieval import retrieve

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = SQLiteStore(Path(self.temp.name) / "test.db")
        self.store.save_document("battery.md", "hash-battery", [
            "A battery management system monitors cell voltage and temperature.",
            "A wiring harness routes power and signals through a vehicle."
        ])

    def tearDown(self):
        self.temp.cleanup()

    def test_retrieves_relevant_chunk_first(self):
        results = retrieve("What does the battery management system monitor?", self.store, 2)
        self.assertTrue(results)
        self.assertIn("battery management", results[0].text.lower())

    def test_no_match_returns_empty(self):
        self.assertEqual(retrieve("quantum astronomy telescope", self.store), [])

if __name__ == "__main__":
    unittest.main()
