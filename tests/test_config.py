import importlib
import os
import unittest
from unittest import mock

ENV = {"WEBEX_BOT_TOKEN": "t", "DEVICE_HOST": "h", "DEVICE_USERNAME": "u",
       "DEVICE_PASSWORD": "p", "ALLOWED_USERS": " A@x.com , b@x.com "}


class TestConfig(unittest.TestCase):
    def load(self, env):
        with mock.patch.dict(os.environ, env, clear=True):
            import config
            return importlib.reload(config)

    def test_allowed_users_are_trimmed_and_lowercased(self):
        c = self.load(ENV)
        self.assertEqual(c.ALLOWED_USERS, {"a@x.com", "b@x.com"})

    def test_default_port(self):
        self.assertEqual(self.load(ENV).DEVICE_PORT, 830)

    @unittest.expectedFailure
    def test_BUG_validate_passes_when_all_vars_set(self):
        # validate() raises NameError (DEVICE_PASSWORD is undefined).
        self.load(ENV).validate()

    @unittest.expectedFailure
    def test_BUG_username_variable_matches_dotenv_name(self):
        # .env uses DEVICE_USERNAME but config.py reads DEVICE_USER.
        self.assertEqual(self.load(ENV).DEVICE_USER, "u")


if __name__ == "__main__":
    unittest.main()
