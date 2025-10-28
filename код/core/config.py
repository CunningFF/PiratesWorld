# core/config.py
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Разрешённый разработчик (для приватных команд)
DEV_USER_ID = os.getenv("DEV_USER_ID")
DEV_USER_ID = int(DEV_USER_ID) if DEV_USER_ID and DEV_USER_ID.isdigit() else None
