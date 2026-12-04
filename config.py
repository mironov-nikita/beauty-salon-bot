import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
# telegram id of the admin who gets new bookings (optional)
ADMIN_ID = int(os.getenv("ADMIN_ID") or 0)

if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN not found, put it in .env (see .env.example)")
