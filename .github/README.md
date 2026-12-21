<p align="center">
  <a href="https://github.com/itzshukla/MultiBanall">
    <img src="https://files.catbox.moe/q6p034.png" alt="Vion Multi Banall" width="100%">
  </a>
</p>

<h3 align="center">
  ─「 ᎠᎬᏢᏞϴᎽ ϴΝ ᎻᎬᎡϴᏦႮ 」─
</h3>

<p align="center">
  <a href="https://dashboard.heroku.com/new?template=https://github.com/itzshukla/MultiBanall">
    <img src="https://img.shields.io/badge/Deploy%20On%20Heroku-purple?style=for-the-badge&logo=heroku" width="220" height="38.45" alt="Deploy On Heroku"/>
  </a>
</p>

<p align="center">
  ━━━━━━━━━━━━━━━━━━━━━━
</p>

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-Async-orange.svg)](https://docs.telethon.dev/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Motor-green.svg)](https://www.mongodb.com/)
[![Repo](https://img.shields.io/badge/GitHub-BanallBot-black.svg)](https://github.com/itzshukla/BanallBot)

</div>

---

## ✨ Features

- **Superfast Mass Actions:** Batched async execution (`asyncio.gather`) for `/banall` and `/unbanall`.
- **FloodWait Protection:** Automatic `FloodWaitError` handling with retry logic so the bot stays stable.
- **Protected Lists:**
  - `SHUKLA` — User IDs that are never banned.
  - `VIONS` — Chat/Group IDs where `/banall` and `/unbanall` are disabled.
- **MongoDB Persistence:** Tracks served users and groups for `/stats` and `/broadcast`.
- **Interactive UI:** Small-caps inline menus (`Help`, `About`, `Moderation`, `Utility & Owner`).
- **Logger Support:** Sends new user start and group join alerts to your `LOGGER_ID`.

---

## 🛠 Commands

### Public Commands
| Command | Description |
| :--- | :--- |
| `/start` | Start the bot and open the main menu |
| `/help` | Open the interactive command center |
| `/banall` | Ban all non-admin, non-protected members in a group |
| `/unbanall` | Unban all banned members in a group |
| `/ping` | Check bot latency and uptime |
| `/repo` | Get repository and network links |

### Owner Commands
| Command | Description |
| :--- | :--- |
| `/broadcast` | Broadcast a text or replied message to all users and groups |
| `/stats` | View live MongoDB user/group counts and uptime |
| `/leave` | Leave the current group or a specified chat ID |
| `/restart` | Restart the bot process |

---

## ⚙️ Environment Variables

| Variable | Required | Description |
| :--- | :---: | :--- |
| `API_ID` | Yes | Telegram API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | Yes | Telegram API Hash from [my.telegram.org](https://my.telegram.org) |
| `BOT_TOKEN` | Yes | Bot token from [@BotFather](https://t.me/BotFather) |
| `OWNER_ID` | Yes | Your Telegram numeric user ID |
| `LOGGER_ID` | Yes | Log group/channel ID (e.g., `-1001234567890`) |
| `MONGO_URI` | Yes | MongoDB connection string |
| `SHUKLA` | No | Space-separated protected user IDs (never banned) |
| `VIONS` | No | Space-separated protected chat IDs (bot won't run ban/unban here) |
| `UPDATE_CHANNEL` | No | Updates channel username without `@` (default: `VionBots`) |
| `SUPPORT_GROUP` | No | Support group username without `@` (default: `VionSupport`) |
| `OWNER_USERNAME` | No | Owner username without `@` (default: `PyxGo`) |

---

## 💻 Local / VPS Setup

```bash
git clone [https://github.com/itzshukla/BanallBot](https://github.com/itzshukla/BanallBot)
cd BanallBot
pip install -r requirements.txt
cp .env.example .env  # or export your environment variables
python3 main.py