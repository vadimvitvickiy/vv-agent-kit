import unittest
from runtime.vvkit.profiles import parse


class Profiles(unittest.TestCase):
    def test_model_is_selected_by_profile(self):
        profile = parse('{"lab": {"runtime":"opencode","model":"example/reviewer"}}')
        self.assertEqual(profile["lab"]["model"], "example/reviewer")

    def test_invalid_routes(self):
        for data in ['{"lab":{"runtime":"codex","model":"other/test"}}',
                     '{"lab":{"runtime":"codex","model":"openai/--flag"}}',
                     '{"x":{"runtime":"opencode"}}',
                     '{"x":{"runtime":"opencode","model":"no-provider"}}',
                     '{"x":{"runtime":"opencode","model":"p/m","allow":"shell"}}',
                     '{"x":{"runtime":"shell","model":"p/m"}}',
                     '{"x":{},"x":{"runtime":"opencode","model":"p/m"}}',
                     '{"offline":{"runtime":"opencode","model":"p/m"}}']:
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse(data)
