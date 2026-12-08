#receives Webex events and sends replies

import hashlib
import hmac
import requests

from flask import Flask, request, jsonify

from config import (
    WEBEX_BOT_TOKEN,
    WEBEX_WEBHOOK_SECRET,
    BOT_EMAIL,
    ALLOWED_WEBEX_EMAILS,
    validate
)

from command_handler import execute_command


app = Flask(__name__)

WEBEX_API = "https://webexapis.com/v1"

# Prevent the same message from being processed twice
# while this application is running.
processed_messages = set()


def verify_webhook_signature(raw_body, signature):
    """Verify that the webhook request came from Webex."""

    if not WEBEX_WEBHOOK_SECRET or not signature:
        return False

    expected_signature = hmac.new(
        WEBEX_WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha1
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)


def get_webex_headers():
    """Return the authorization headers for Webex API requests."""

    if not WEBEX_BOT_TOKEN:
        raise ValueError("Missing WEBEX_BOT_TOKEN in .env")

    return {
        "Authorization": f"Bearer {WEBEX_BOT_TOKEN}",
        "Content-Type": "application/json"
    }


def get_message(message_id):
    """Retrieve the full message details from Webex."""

    response = requests.get(
        f"{WEBEX_API}/messages/{message_id}",
        headers=get_webex_headers(),
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def send_message(room_id, text):
    """Send a reply to the Webex room."""

    response = requests.post(
        f"{WEBEX_API}/messages",
        headers=get_webex_headers(),
        json={
            "roomId": room_id,
            "text": text
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def remove_bot_mention(message_text):
    """Remove the bot mention before passing the command to the parser."""

    text = message_text.strip()

    # In group spaces Webex puts the bot's name before the command,
    # for example "Netbot-L1 /help". Drop everything before the first "/".
    if text and not text.startswith("/"):
        slash = text.find("/")

        if slash != -1:
            return text[slash:].strip()

    return text


@app.route("/webhook", methods=["POST"])
def receive_webhook():
    """Receive and process new Webex message events."""

    raw_body = request.get_data()
    signature = request.headers.get("X-Spark-Signature")

    if not verify_webhook_signature(raw_body, signature):
        return jsonify({"error": "Invalid webhook signature"}), 401

    event = request.get_json(silent=True)

    if not isinstance(event, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    if event.get("resource") != "messages":
        return "", 204

    if event.get("event") != "created":
        return "", 204

    message_id = (event.get("data") or {}).get("id")

    if not message_id:
        return "", 400

    if message_id in processed_messages:
        return "", 200

    processed_messages.add(message_id)

    try:
        message = get_message(message_id)

        sender_email = message.get("personEmail", "").lower()

        # Ignore messages sent by the bot itself (prevents reply loops).
        if not sender_email or sender_email == BOT_EMAIL.lower():
            return "", 204
        room_id = message.get("roomId")
        message_text = message.get("text", "")

        # Only approved users can execute commands.
        if sender_email not in ALLOWED_WEBEX_EMAILS:
            send_message(
                room_id,
                "You are not authorized to execute NetBot-L1 commands."
            )
            return "", 200

        command_text = remove_bot_mention(message_text)

        try:
            result = execute_command(command_text)

            send_message(room_id, str(result))

        except ValueError as error:
            send_message(room_id, f"Command error: {error}")

        except Exception:
            app.logger.exception("Command execution failed")
            send_message(
                room_id,
                "The command could not be completed. "
                "Check the bot logs for details."
            )

    except requests.RequestException:
        app.logger.exception("Webex API request failed")

    return "", 200


@app.route("/", methods=["GET"])
def home():
    return "NetBot-L1 is running."


if __name__ == "__main__":
    validate()
    app.run(host="0.0.0.0", port=5000, debug=False)
