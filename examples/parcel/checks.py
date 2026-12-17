import unittest

from pricing import extra_blocks, postage


class Pricing(unittest.TestCase):
    def test_included(self):
        self.assertEqual([postage(0), postage(500)], [425, 425])

    def test_first_gram(self):
        self.assertEqual(postage(501), 500)

    def test_next_block(self):
        self.assertEqual(postage(751), 575)

    def test_exact(self):
        self.assertEqual(postage(1000), 575)

    def test_large_integer(self):
        self.assertEqual(extra_blocks(10**22 + 1, 0, 100), 10**20 + 1)

    def test_different_rate(self):
        self.assertEqual(extra_blocks(23, 8, 7), 3)

    def test_invalid_rate(self):
        with self.assertRaises(ValueError):
            extra_blocks(22, 8, 0)
