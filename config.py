import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
LOGGER_ID = int(os.getenv("LOGGER_ID", "0"))
MONGO_URI = os.getenv("MONGO_URI", "")

UPDATE_CHANNEL = os.getenv("UPDATE_CHANNEL", "VionBots")
SUPPORT_GROUP = os.getenv("SUPPORT_GROUP", "VionSupport")
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "PyxGo")
REPO_URL = os.getenv("REPO_URL", "https://github.com/itzshukla/BanallBot")

START_IMG = os.getenv("START_IMG", "https://files.catbox.moe/q6p034.png")
REPO_IMG = os.getenv("REPO_IMG", "https://files.catbox.moe/f9grtf.jpg")

SHUKLA = [
    int(x) for x in os.getenv("SHUKLA", str(OWNER_ID)).split() if x.strip().lstrip("-").isdigit()
]
if OWNER_ID and OWNER_ID not in SHUKLA:
    SHUKLA.append(OWNER_ID)

VIONS = [
    int(x) for x in os.getenv("VIONS", "").split() if x.strip().lstrip("-").isdigit()
]