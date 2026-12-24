import tempfile
import unittest
from pathlib import Path

import bundle


class Export(unittest.TestCase):
    def test_complete_and_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            kit = Path(temp) / 'kit'
            metadata = bundle.export(kit)
            self.assertEqual(metadata['version'], (kit / 'VERSION').read_text().strip())
            (kit / 'stacks/swift/review.md').unlink()
            self.assertNotEqual(metadata['sha256'], bundle.identity(kit))
            with self.assertRaisesRegex(ValueError, 'review.md'):
                bundle.validate(kit)
