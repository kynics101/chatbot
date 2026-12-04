#loads env variables and configs

import os

WEBEX_TOKEN   = os.getenv("WEBEX_BOT_TOKEN", "")
BOT_EMAIL     = os.getenv("WEBEX_BOT_EMAIL", "")      # e.g. netbot-l1@webex.bot
DEVICE_HOST   = os.getenv("DEVICE_HOST", "")
DEVICE_PORT   = int(os.getenv("DEVICE_PORT", "830"))
DEVICE_USER   = os.getenv("DEVICE_USER", "")
DEVICE_PASS   = os.getenv("DEVICE_PASSWORD", "")
ALLOWED_USERS = {u.strip().lower()
                 for u in os.getenv("ALLOWED_USERS", "").split(",") if u.strip()}

def validate():
    missing = [n for n, v in {"WEBEX_BOT_TOKEN": WEBEX_TOKEN,
               "DEVICE_HOST": DEVICE_HOST, "DEVICE_USER": DEVICE_USER,
               "DEVICE_PASSWORD": DEVICE_PASSWORD}.items() if not v]
    if missing:
        raise RuntimeError(f"Missing env vars: {', '.join(missing)}")