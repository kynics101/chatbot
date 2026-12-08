import importlib
import os
import unittest
from unittest import mock

ENV = {"WEBEX_BOT_TOKEN": "t", "WEBEX_WEBHOOK_SECRET": "s",
       "WEBEX_BOT_EMAIL": "bot@webex.bot", "DEVICE_HOST": "h",
       "DEVICE_USERNAME": "u", "DEVICE_PASSWORD": "p",
       "ALLOWED_WEBEX_EMAILS": " A@x.com , b@x.com "}


class TestConfig(unittest.TestCase):
    def load(self, env):
        with mock.patch.dict(os.environ, env, clear=True):
            import config
            return importlib.reload(config)

    def test_allowed_users_are_trimmed_and_lowercased(self):
        c = self.load(ENV)
        self.assertEqual(c.ALLOWED_WEBEX_EMAILS, {"a@x.com", "b@x.com"})

    def test_default_port(self):
        self.assertEqual(self.load(ENV).DEVICE_PORT, 830)

    def test_validate_passes_when_all_vars_set(self):
        self.load(ENV).validate()

    def test_validate_reports_missing_vars(self):
        env = dict(ENV)
        del env["DEVICE_PASSWORD"]
        with self.assertRaises(RuntimeError) as ctx:
            self.load(env).validate()
        self.assertIn("DEVICE_PASSWORD", str(ctx.exception))

    def test_username_variable_matches_dotenv_name(self):
        self.assertEqual(self.load(ENV).DEVICE_USERNAME, "u")


if __name__ == "__main__":
    unittest.main()
