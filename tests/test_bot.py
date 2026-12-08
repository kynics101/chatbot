"""Unit tests for bot.py: webhook handling with Webex and the handler mocked."""
import hashlib
import hmac
import json
import os
import unittest
from unittest import mock

SECRET = "testsecret"
BOT = "bot@webex.bot"
ENV = {"WEBEX_BOT_TOKEN": "t", "WEBEX_WEBHOOK_SECRET": SECRET,
       "WEBEX_BOT_EMAIL": BOT, "DEVICE_HOST": "h", "DEVICE_USERNAME": "u",
       "DEVICE_PASSWORD": "p", "ALLOWED_WEBEX_EMAILS": "ok@x.com"}

with mock.patch.dict(os.environ, ENV, clear=True):
    import importlib
    import config
    importlib.reload(config)
    import bot
    importlib.reload(bot)


def post(client, body, secret=SECRET):
    raw = json.dumps(body).encode()
    sig = hmac.new(secret.encode(), raw, hashlib.sha1).hexdigest()
    return client.post("/webhook", data=raw,
                       headers={"X-Spark-Signature": sig,
                                "Content-Type": "application/json"})


def event(msg_id):
    return {"resource": "messages", "event": "created", "data": {"id": msg_id}}


class TestWebhook(unittest.TestCase):
    def setUp(self):
        bot.processed_messages.clear()
        self.client = bot.app.test_client()

    def test_bad_signature_returns_401(self):
        r = post(self.client, event("1"), secret="wrong")
        self.assertEqual(r.status_code, 401)

    def test_missing_signature_returns_401(self):
        r = self.client.post("/webhook", json=event("1"))
        self.assertEqual(r.status_code, 401)

    @mock.patch.object(bot, "send_message")
    @mock.patch.object(bot, "get_message")
    def test_unapproved_sender_is_refused(self, get, send):
        get.return_value = {"personEmail": "stranger@x.com", "roomId": "r",
                            "text": "/help"}
        with mock.patch.object(bot, "execute_command") as ex:
            post(self.client, event("2"))
            ex.assert_not_called()
        self.assertIn("not authorized", send.call_args[0][1])

    @mock.patch.object(bot, "send_message")
    @mock.patch.object(bot, "get_message")
    def test_message_from_the_bot_is_ignored(self, get, send):
        get.return_value = {"personEmail": BOT, "roomId": "r", "text": "hi"}
        r = post(self.client, event("3"))
        self.assertEqual(r.status_code, 204)
        send.assert_not_called()

    @mock.patch.object(bot, "send_message")
    @mock.patch.object(bot, "get_message")
    def test_same_message_is_not_processed_twice(self, get, send):
        get.return_value = {"personEmail": "ok@x.com", "roomId": "r",
                            "text": "/help"}
        with mock.patch.object(bot, "execute_command", return_value="ok") as ex:
            post(self.client, event("4"))
            post(self.client, event("4"))
            self.assertEqual(ex.call_count, 1)

    @mock.patch.object(bot, "send_message")
    @mock.patch.object(bot, "get_message")
    def test_valueerror_becomes_command_error_reply(self, get, send):
        get.return_value = {"personEmail": "ok@x.com", "roomId": "r",
                            "text": "/bogus"}
        post(self.client, event("5"))
        self.assertIn("Command error", send.call_args[0][1])

    @mock.patch.object(bot, "send_message")
    @mock.patch.object(bot, "get_message")
    def test_mention_prefix_is_removed(self, get, send):
        get.return_value = {"personEmail": "ok@x.com", "roomId": "r",
                            "text": "NetBot-L1 /help"}
        post(self.client, event("6"))
        self.assertIn("Available NetBot-L1 commands", send.call_args[0][1])


class TestRemoveMention(unittest.TestCase):
    def test_strips_text_before_slash(self):
        self.assertEqual(bot.remove_bot_mention("Bot /desc Gi2 x"), "/desc Gi2 x")

    def test_plain_command_unchanged(self):
        self.assertEqual(bot.remove_bot_mention(" /help "), "/help")


if __name__ == "__main__":
    unittest.main()
