import unittest
from autorag.chunking import split_text

class ChunkingTests(unittest.TestCase):
    def test_empty_text_returns_no_chunks(self):
        self.assertEqual(split_text("   "), [])

    def test_chunks_respect_size_and_overlap(self):
        text = " ".join(f"word{i}" for i in range(100))
        chunks = split_text(text, chunk_size=100, overlap=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 100 for chunk in chunks))

    def test_invalid_overlap_rejected(self):
        with self.assertRaises(ValueError):
            split_text("hello", 100, 100)

if __name__ == "__main__":
    unittest.main()
