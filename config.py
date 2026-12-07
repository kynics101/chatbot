#loads env variables and configs

import os

from dotenv import load_dotenv

load_dotenv()

WEBEX_BOT_TOKEN   = os.getenv("WEBEX_BOT_TOKEN", "")
WEBEX_WEBHOOK_SECRET=os.getenv("WEBEX_WEBHOOK_SECRET","")

BOT_EMAIL     = os.getenv("WEBEX_BOT_EMAIL", "")      # e.g. netbot-l1@webex.bot
DEVICE_HOST   = os.getenv("DEVICE_HOST", "")
DEVICE_PORT   = int(os.getenv("DEVICE_PORT", "830"))
DEVICE_USERNAME = os.getenv("DEVICE_USERNAME", "")
DEVICE_PASSWORD = os.getenv("DEVICE_PASSWORD", "")
ALLOWED_WEBEX_EMAILS = {u.strip().lower()
                 for u in os.getenv("ALLOWED_WEBEX_EMAILS", "").split(",") if u.strip()}

def validate():
    missing = [n for n, v in {"WEBEX_BOT_TOKEN": WEBEX_BOT_TOKEN,
               "WEBEX_WEBHOOK_SECRET": WEBEX_WEBHOOK_SECRET,
               "WEBEX_BOT_EMAIL": BOT_EMAIL,
               "ALLOWED_WEBEX_EMAILS": ALLOWED_WEBEX_EMAILS,
               "DEVICE_HOST": DEVICE_HOST,
               "DEVICE_USERNAME": DEVICE_USERNAME,
               "DEVICE_PASSWORD": DEVICE_PASSWORD}.items() if not v]
    if missing:
        raise RuntimeError(f"Missing env vars: {', '.join(missing)}")