import asyncio
import logging
import os
import sys
import time

from motor.motor_asyncio import AsyncIOMotorClient
from telethon import Button, TelegramClient, events
from telethon.errors import FloodWaitError
from telethon.tl.functions.channels import EditBannedRequest, LeaveChannelRequest
from telethon.tl.types import (
    ChannelParticipantsAdmins,
    ChannelParticipantsKicked,
    ChatBannedRights,
)

from config import (
    API_HASH,
    API_ID,
    BOT_TOKEN,
    LOGGER_ID,
    MONGO_URI,
    OWNER_ID,
    OWNER_USERNAME,
    REPO_IMG,
    REPO_URL,
    SHUKLA,
    START_IMG,
    SUPPORT_GROUP,
    UPDATE_CHANNEL,
    VIONS,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
LOGGER = logging.getLogger(__name__)

START_TIME = time.time()


mongo = AsyncIOMotorClient(MONGO_URI)
db = mongo.ShashankBanall
usersdb = db.tgusersdb
chatsdb = db.chats


bot = TelegramClient("VionBanAll", API_ID, API_HASH).start(bot_token=BOT_TOKEN)
bot.flood_sleep_threshold = 60

BAN_RIGHTS = ChatBannedRights(until_date=None, view_messages=True)
UNBAN_RIGHTS = ChatBannedRights(until_date=None, view_messages=False)

BATCH_SIZE = 15


async def add_served_user(user_id: int):
    if not await usersdb.find_one({"user_id": user_id}):
        await usersdb.insert_one({"user_id": user_id})


async def add_served_chat(chat_id: int):
    if not await chatsdb.find_one({"chat_id": chat_id}):
        await chatsdb.insert_one({"chat_id": chat_id})


async def get_served_users():
    return [u async for u in usersdb.find({})]


async def get_served_chats():
    return [c async for c in chatsdb.find({})]


def get_readable_time(seconds: int) -> str:
    minutes, sec = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{sec}s")
    return " ".join(parts)


# Keyboards
def start_buttons(bot_username: str):
    return [
        [Button.url("• ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ •", f"https://t.me/{bot_username}?startgroup=true")],
        [
            Button.url("• ᴏᴡɴᴇʀ •", f"https://t.me/{OWNER_USERNAME}"),
            Button.inline("• ᴀʙᴏᴜᴛ •", data=b"about"),
        ],
        [
            Button.url("• ᴜᴘᴅᴀᴛᴇs •", f"https://t.me/{UPDATE_CHANNEL}"),
            Button.url("• sᴜᴘᴘᴏʀᴛ •", f"https://t.me/{SUPPORT_GROUP}"),
        ],
        [Button.inline("• ʜᴇʟᴘ & ᴄᴏᴍᴍᴀɴᴅs •", data=b"help")],
    ]


def help_buttons():
    return [
        [
            Button.inline("• ᴍᴏᴅᴇʀᴀᴛɪᴏɴ •", data=b"help_mod"),
            Button.inline("• ᴜᴛɪʟɪᴛʏ •", data=b"help_util"),
        ],
        [Button.inline("• ʙᴀᴄᴋ ᴛᴏ ᴍᴇɴᴜ •", data=b"back")],
    ]


def back_help_buttons():
    return [
        [
            Button.inline("• ʙᴀᴄᴋ •", data=b"help"),
            Button.inline("• ʜᴏᴍᴇ •", data=b"back"),
        ]
    ]


def back_buttons():
    return [[Button.inline("• ʙᴀᴄᴋ ᴛᴏ ᴍᴇɴᴜ •", data=b"back")]]


# Captions
START_CAPTION = (
    "**• ᴡᴇʟᴄᴏᴍᴇ [{name}](tg://user?id={uid}) ᴛᴏ ʙᴀɴᴀʟʟ ʙᴏᴛ**\n\n"
    "ᴀ ꜰᴀsᴛ, ʟɪɢʜᴛᴡᴇɪɢʜᴛ, ᴀɴᴅ ᴘᴏᴡᴇʀꜰᴜʟ ɢʀᴏᴜᴘ ᴍᴏᴅᴇʀᴀᴛɪᴏɴ ʙᴏᴛ ʙᴜɪʟᴛ ꜰᴏʀ ʜɪɢʜ-sᴘᴇᴇᴅ ᴀᴄᴛɪᴏɴs.\n\n"
    "**• ǫᴜɪᴄᴋ sᴇᴛᴜᴘ:**\n"
    "1. ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ.\n"
    "2. ᴘʀᴏᴍᴏᴛᴇ ᴍᴇ ᴀs **ᴀᴅᴍɪɴ** ᴡɪᴛʜ **ʙᴀɴ ᴜsᴇʀs** ᴘᴇʀᴍɪssɪᴏɴ.\n"
    "3. ᴜsᴇ `/help` ᴛᴏ ᴇxᴘʟᴏʀᴇ ᴀʟʟ ᴄᴏᴍᴍᴀɴᴅs.\n\n"
    f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
)

HELP_MAIN_CAPTION = (
    "**• ʙᴀɴ-ᴀʟʟ ᴄᴏᴍᴍᴀɴᴅ ᴄᴇɴᴛᴇʀ :-**\n\n"
    "sᴇʟᴇᴄᴛ ᴀ ᴄᴀᴛᴇɢᴏʀʏ ʙᴇʟᴏᴡ ᴛᴏ ᴠɪᴇᴡ ᴀʟʟ ᴀᴠᴀɪʟᴀʙʟᴇ ᴄᴏᴍᴍᴀɴᴅs ᴀɴᴅ ᴛʜᴇɪʀ ᴜsᴀɢᴇ.\n\n"
    "**• ᴍᴏᴅᴇʀᴀᴛɪᴏɴ :** ʙᴀɴᴀʟʟ, ᴜɴʙᴀɴᴀʟʟ\n"
    "**• ᴜᴛɪʟɪᴛʏ & ᴏᴡɴᴇʀ :** ᴘɪɴɢ, ʀᴇᴘᴏ, sᴛᴀᴛs, ʙʀᴏᴀᴅᴄᴀsᴛ, ʟᴇᴀᴠᴇ, ʀᴇsᴛᴀʀᴛ\n\n"
    f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
)

HELP_MOD_CAPTION = (
    "**• ᴍᴏᴅᴇʀᴀᴛɪᴏɴ ᴄᴏᴍᴍᴀɴᴅs :-**\n\n"
    "• `/banall` – ʙᴀɴ ᴀʟʟ ɴᴏɴ-ᴀᴅᴍɪɴ ᴍᴇᴍʙᴇʀs\n"
    "• `/unbanall` – ᴜɴʙᴀɴ ᴀʟʟ ʙᴀɴɴᴇᴅ ᴍᴇᴍʙᴇʀs\n\n"
    f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
)

HELP_UTIL_CAPTION = (
    "**• ᴜᴛɪʟɪᴛʏ & ᴏᴡɴᴇʀ ᴄᴏᴍᴍᴀɴᴅs :-**\n\n"
    "**• ɢᴇɴᴇʀᴀʟ ᴄᴏᴍᴍᴀɴᴅs :**\n"
    "• `/start` – sᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ\n"
    "• `/help` – ᴏᴘᴇɴ ᴄᴏᴍᴍᴀɴᴅ ᴍᴇɴᴜ\n"
    "• `/ping` – ᴄʜᴇᴄᴋ ʙᴏᴛ ʟᴀᴛᴇɴᴄʏ & ᴜᴘᴛɪᴍᴇ\n"
    "• `/repo` – ɢᴇᴛ ʀᴇᴘᴏsɪᴛᴏʀʏ & ɴᴇᴛᴡᴏʀᴋ ʟɪɴᴋs\n\n"
    "**• ᴏᴡɴᴇʀ ᴄᴏᴍᴍᴀɴᴅs :**\n"
    "• `/broadcast` – ʙʀᴏᴀᴅᴄᴀsᴛ ᴛᴏ ᴀʟʟ ᴜsᴇʀs & ɢʀᴏᴜᴘs\n"
    "• `/stats` – ᴠɪᴇᴡ ʟɪᴠᴇ ᴅᴀᴛᴀʙᴀsᴇ sᴛᴀᴛɪsᴛɪᴄs\n"
    "• `/leave` – ʟᴇᴀᴠᴇ ᴄᴜʀʀᴇɴᴛ ᴏʀ ᴛᴀʀɢᴇᴛ ɢʀᴏᴜᴘ\n"
    "• `/restart` – ʀᴇsᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ\n\n"
    f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
)


# Fast Action Worker with FloodWait Retry
async def safe_edit_banned(chat_id: int, user_id: int, rights: ChatBannedRights) -> bool:
    for _ in range(3):
        try:
            await bot(EditBannedRequest(chat_id, user_id, rights))
            return True
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + 1)
        except Exception:
            return False
    return False


@bot.on(events.NewMessage(pattern=r"^/(start|help)(?:@\w+)?(?:\s|$)"))
async def start_help_handler(event):
    sender = await event.get_sender()
    if sender:
        await add_served_user(sender.id)

    me = await bot.get_me()
    cmd = event.pattern_match.group(1).lower()

    if cmd == "help":
        await bot.send_file(
            event.chat_id,
            file=START_IMG,
            caption=HELP_MAIN_CAPTION,
            buttons=help_buttons(),
            link_preview=False,
        )
        return

    name = sender.first_name if sender and sender.first_name else "User"
    uid = sender.id if sender else 0
    await bot.send_file(
        event.chat_id,
        file=START_IMG,
        caption=START_CAPTION.format(name=name, uid=uid),
        buttons=start_buttons(me.username),
        link_preview=False,
    )

    if event.is_private and LOGGER_ID and sender:
        try:
            uname = f"@{sender.username}" if sender.username else "None"
            await bot.send_message(
                LOGGER_ID,
                f"**• ɴᴇᴡ ᴜsᴇʀ sᴛᴀʀᴛᴇᴅ ʙᴏᴛ**\n\n"
                f"**• ɴᴀᴍᴇ :** [{name}](tg://user?id={uid})\n"
                f"**• ᴜsᴇʀɴᴀᴍᴇ :** {uname}\n"
                f"**• ɪᴅ :** `{uid}`",
            )
        except Exception:
            pass


@bot.on(events.NewMessage(pattern=r"^/repo(?:@\w+)?(?:\s|$)"))
async def repo_handler(event):
    await bot.send_file(
        event.chat_id,
        file=REPO_IMG,
        caption=(
            "**• ᴠɪᴏɴ ʀᴇᴘᴏ & ɴᴇᴛᴡᴏʀᴋ •**\n\n"
            "ꜰᴏʀᴋ ᴏʀ ᴅᴇᴘʟᴏʏ ʏᴏᴜʀ ᴏᴡɴ ɪɴsᴛᴀɴᴄᴇ ᴜsɪɴɢ ᴛʜᴇ ʀᴇᴘᴏsɪᴛᴏʀʏ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ.\n\n"
            f"**• ᴜᴘᴅᴀᴛᴇs :** @{UPDATE_CHANNEL}\n"
            f"**• sᴜᴘᴘᴏʀᴛ :** @{SUPPORT_GROUP}\n"
            f"**• ᴅᴇᴠᴇʟᴏᴘᴇʀ :** @{OWNER_USERNAME}"
        ),
        buttons=[
            [Button.url("• ꜰᴏʀᴋ ʀᴇᴘᴏsɪᴛᴏʀʏ •", REPO_URL)],
            [
                Button.url("• ᴜᴘᴅᴀᴛᴇs •", f"https://t.me/{UPDATE_CHANNEL}"),
                Button.url("• sᴜᴘᴘᴏʀᴛ •", f"https://t.me/{SUPPORT_GROUP}"),
            ],
        ],
        link_preview=False,
    )


@bot.on(events.CallbackQuery)
async def callback_handler(event):
    data = event.data
    me = await bot.get_me()
    sender = await event.get_sender()
    name = sender.first_name if sender and sender.first_name else "User"
    uid = sender.id if sender else 0

    try:
        if data == b"help":
            await event.edit(HELP_MAIN_CAPTION, buttons=help_buttons(), link_preview=False)
        elif data == b"help_mod":
            await event.edit(HELP_MOD_CAPTION, buttons=back_help_buttons(), link_preview=False)
        elif data == b"help_util":
            await event.edit(HELP_UTIL_CAPTION, buttons=back_help_buttons(), link_preview=False)
        elif data == b"about":
            await event.edit(
                (
                    "**• ᴀʙᴏᴜᴛ ᴠɪᴏɴ ʙᴀɴᴀʟʟ ʙᴏᴛ**\n\n"
                    "**• ʙᴏᴛ ɴᴀᴍᴇ :** ᴠɪᴏɴ ʙᴀɴᴀʟʟ ʙᴏᴛ\n"
                    "**• ꜰʀᴀᴍᴇᴡᴏʀᴋ :** ᴛᴇʟᴇᴛʜᴏɴ (ᴀsʏɴᴄ)\n"
                    "**• ᴅᴀᴛᴀʙᴀsᴇ :** ᴍᴏɴɢᴏᴅʙ (ᴍᴏᴛᴏʀ)\n"
                    f"**• ɴᴇᴛᴡᴏʀᴋ :** @{UPDATE_CHANNEL}\n"
                    f"**• sᴜᴘᴘᴏʀᴛ :** @{SUPPORT_GROUP}\n"
                    f"**• ᴅᴇᴠᴇʟᴏᴘᴇʀ :** @{OWNER_USERNAME}\n\n"
                    "ʙᴜɪʟᴛ ꜰᴏʀ ʜɪɢʜ-sᴘᴇᴇᴅ ᴍᴀss ᴍᴏᴅᴇʀᴀᴛɪᴏɴ ᴡɪᴛʜ ᴀɴᴛɪ-ꜰʟᴏᴏᴅ ᴘʀᴏᴛᴇᴄᴛɪᴏɴ."
                ),
                buttons=back_buttons(),
                link_preview=False,
            )
        elif data == b"back":
            await event.edit(
                START_CAPTION.format(name=name, uid=uid),
                buttons=start_buttons(me.username),
                link_preview=False,
            )
    except Exception:
        pass
    await event.answer()


@bot.on(events.ChatAction)
async def join_watcher(event):
    if event.user_added or event.user_joined:
        me = await bot.get_me()
        added_users = await event.get_users()
        if any(u.id == me.id for u in added_users):
            await add_served_chat(event.chat_id)
            chat = await event.get_chat()
            title = getattr(chat, "title", "Group")
            await bot.send_file(
                event.chat_id,
                file=START_IMG,
                caption=(
                    "**• ᴛʜᴀɴᴋs ꜰᴏʀ ᴀᴅᴅɪɴɢ ᴠɪᴏɴ • ʙᴀɴᴀʟʟ ʙᴏᴛ !**\n\n"
                    "• ᴘʟᴇᴀsᴇ ᴘʀᴏᴍᴏᴛᴇ ᴍᴇ ᴛᴏ **ᴀᴅᴍɪɴ** ᴡɪᴛʜ **ʙᴀɴ ᴜsᴇʀs** ᴘᴇʀᴍɪssɪᴏɴ ᴛᴏ ᴜsᴇ ᴍᴏᴅᴇʀᴀᴛɪᴏɴ ᴄᴏᴍᴍᴀɴᴅs.\n\n"
                    f"**• ᴜᴘᴅᴀᴛᴇs :** @{UPDATE_CHANNEL} | **• sᴜᴘᴘᴏʀᴛ :** @{SUPPORT_GROUP}"
                ),
                buttons=[
                    [
                        Button.url("• ᴜᴘᴅᴀᴛᴇs •", f"https://t.me/{UPDATE_CHANNEL}"),
                        Button.url("• sᴜᴘᴘᴏʀᴛ •", f"https://t.me/{SUPPORT_GROUP}"),
                    ]
                ],
                link_preview=False,
            )
            if LOGGER_ID:
                try:
                    await bot.send_message(
                        LOGGER_ID,
                        f"**• ʙᴏᴛ ᴀᴅᴅᴇᴅ ᴛᴏ ɴᴇᴡ ɢʀᴏᴜᴘ**\n\n"
                        f"**• ᴛɪᴛʟᴇ :** {title}\n"
                        f"**• ɪᴅ :** `{event.chat_id}`",
                    )
                except Exception:
                    pass


@bot.on(events.NewMessage(pattern=r"^/banall(?:@\w+)?(?:\s|$)"))
async def banall_handler(event):
    if not event.is_group:
        return await event.reply("**• ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ ɪɴ ᴀ ɢʀᴏᴜᴘ.**")

    if event.chat_id in VIONS:
        return await event.reply("**• ᴛʜɪs ɢʀᴏᴜᴘ ɪs ᴘʀᴏᴛᴇᴄᴛᴇᴅ ʙʏ ᴠɪᴏɴ sᴇᴄᴜʀɪᴛʏ.**")

    try:
        await event.delete()
    except Exception:
        pass

    chat = await event.get_chat()
    me = await bot.get_me()
    if not (getattr(chat, "admin_rights", None) or getattr(chat, "creator", False)):
        return await event.reply("**• ɪ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴅᴍɪɴ ʀɪɢʜᴛs ᴛᴏ ʙᴀɴ ᴍᴇᴍʙᴇʀs.**")

    await add_served_chat(event.chat_id)
    start_ts = time.time()
    status_msg = await bot.send_message(event.chat_id, "**• ʙᴀɴᴀʟʟ ᴘʀᴏᴄᴇss sᴛᴀʀᴛᴇᴅ...**")

    admin_ids = set()
    try:
        async for adm in bot.iter_participants(event.chat_id, filter=ChannelParticipantsAdmins):
            admin_ids.add(adm.id)
    except Exception:
        pass

    safe_ids = admin_ids | set(SHUKLA) | {me.id}
    targets = []
    skipped = 0

    async for user in bot.iter_participants(event.chat_id):
        if user.id in safe_ids:
            skipped += 1
        else:
            targets.append(user.id)

    banned = 0
    failed = 0

    for i in range(0, len(targets), BATCH_SIZE):
        batch = targets[i : i + BATCH_SIZE]
        results = await asyncio.gather(
            *(safe_edit_banned(event.chat_id, uid, BAN_RIGHTS) for uid in batch)
        )
        banned += sum(1 for r in results if r)
        failed += sum(1 for r in results if not r)

    elapsed = round(time.time() - start_ts, 2)
    title = getattr(chat, "title", "Group")
    await status_msg.edit(
        f"**✅ ʙᴀɴ-ᴀʟʟ ᴏᴘᴇʀᴀᴛɪᴏɴ ᴄᴏᴍᴘʟᴇᴛᴇᴅ**\n\n"
        f"**• ɢʀᴏᴜᴘ :** {title}\n"
        f"**• ʙᴀɴɴᴇᴅ :** `{banned}`\n"
        f"**• sᴋɪᴘᴘᴇᴅ :** `{skipped}`\n"
        f"**• ꜰᴀɪʟᴇᴅ :** `{failed}`\n"
        f"**• ᴛɪᴍᴇ ᴛᴀᴋᴇɴ :** `{elapsed}s`\n\n"
        f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
    )


@bot.on(events.NewMessage(pattern=r"^/unbanall(?:@\w+)?(?:\s|$)"))
async def unbanall_handler(event):
    if not event.is_group:
        return await event.reply("**• ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ ɪɴ ᴀ ɢʀᴏᴜᴘ.**")

    if event.chat_id in VIONS:
        return await event.reply("**• ᴛʜɪs ɢʀᴏᴜᴘ ɪs ᴘʀᴏᴛᴇᴄᴛᴇᴅ ʙʏ ᴠɪᴏɴ sᴇᴄᴜʀɪᴛʏ.**")

    chat = await event.get_chat()
    if not (getattr(chat, "admin_rights", None) or getattr(chat, "creator", False)):
        return await event.reply("**• ɪ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀᴅᴍɪɴ ʀɪɢʜᴛs ᴛᴏ ᴜɴʙᴀɴ ᴍᴇᴍʙᴇʀs.**")

    await add_served_chat(event.chat_id)
    start_ts = time.time()
    status_msg = await event.reply("**• ᴜɴʙᴀɴᴀʟʟ ᴘʀᴏᴄᴇss sᴛᴀʀᴛᴇᴅ...**")

    targets = [
        user.id
        async for user in bot.iter_participants(event.chat_id, filter=ChannelParticipantsKicked)
    ]

    unbanned = 0
    failed = 0

    for i in range(0, len(targets), BATCH_SIZE):
        batch = targets[i : i + BATCH_SIZE]
        results = await asyncio.gather(
            *(safe_edit_banned(event.chat_id, uid, UNBAN_RIGHTS) for uid in batch)
        )
        unbanned += sum(1 for r in results if r)
        failed += sum(1 for r in results if not r)

    elapsed = round(time.time() - start_ts, 2)
    title = getattr(chat, "title", "Group")
    await status_msg.edit(
        f"**✅ ᴜɴ-ʙᴀɴᴀʟʟ ᴏᴘᴇʀᴀᴛɪᴏɴ ᴄᴏᴍᴘʟᴇᴛᴇᴅ**\n\n"
        f"**• ɢʀᴏᴜᴘ :** {title}\n"
        f"**• ᴜɴʙᴀɴɴᴇᴅ :** `{unbanned}`\n"
        f"**• ꜰᴀɪʟᴇᴅ :** `{failed}`\n"
        f"**• ᴛɪᴍᴇ ᴛᴀᴋᴇɴ :** `{elapsed}s`\n\n"
        f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
    )


@bot.on(events.NewMessage(pattern=r"^/ping(?:@\w+)?(?:\s|$)"))
async def ping_handler(event):
    start = time.time()
    msg = await event.reply("**• ᴘɪɴɢɪɴɢ...**")
    ms = round((time.time() - start) * 1000)
    uptime = get_readable_time(int(time.time() - START_TIME))
    await msg.edit(
        f"**• ʙᴀɴ-ᴀʟʟ sʏsᴛᴇᴍ sᴛᴀᴛᴜs •**\n\n"
        f"**• ʟᴀᴛᴇɴᴄʏ :** `{ms} ms`\n"
        f"**• ᴜᴘᴛɪᴍᴇ :** `{uptime}`\n\n"
        f"**• ᴘᴏᴡᴇʀᴇᴅ ʙʏ @{UPDATE_CHANNEL}.**"
    )


@bot.on(events.NewMessage(pattern=r"^/stats(?:@\w+)?(?:\s|$)"))
async def stats_handler(event):
    if event.sender_id != OWNER_ID:
        return
    try:
        users_count = await usersdb.count_documents({})
        chats_count = await chatsdb.count_documents({})
        uptime = get_readable_time(int(time.time() - START_TIME))
        me = await bot.get_me()
        await event.reply(
            "**• ᴠɪᴏɴ ʙᴏᴛ sᴛᴀᴛɪsᴛɪᴄs •**\n\n"
            f"**• ᴛᴏᴛᴀʟ ᴜsᴇʀs :** `{users_count}`\n"
            f"**• ᴛᴏᴛᴀʟ ɢʀᴏᴜᴘs :** `{chats_count}`\n"
            f"**• ᴜᴘᴛɪᴍᴇ :** `{uptime}`\n"
            f"**• ʙᴏᴛ :** @{me.username}"
        )
    except Exception as e:
        await event.reply(f"**• ᴇʀʀᴏʀ ꜰᴇᴛᴄʜɪɴɢ sᴛᴀᴛs :**\n`{e}`")


@bot.on(events.NewMessage(pattern=r"^/broadcast(?:@\w+)?(?:\s|$)"))
async def broadcast_handler(event):
    if event.sender_id != OWNER_ID:
        return

    reply_msg = await event.get_reply_message()
    parts = event.text.split(maxsplit=1)
    text = parts[1] if len(parts) > 1 else None

    if not reply_msg and not text:
        return await event.reply("**• ᴜsᴀɢᴇ:** `/broadcast <text>` ᴏʀ ʀᴇᴘʟʏ ᴛᴏ ᴀɴʏ ᴍᴇssᴀɢᴇ.")

    progress = await event.reply("**• ʙʀᴏᴀᴅᴄᴀsᴛ sᴛᴀʀᴛᴇᴅ...**")
    sent_users = 0
    sent_chats = 0
    failed = 0

    for user in await get_served_users():
        try:
            if reply_msg:
                await bot.send_message(user["user_id"], reply_msg)
            else:
                await bot.send_message(user["user_id"], text)
            sent_users += 1
            await asyncio.sleep(0.15)
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + 1)
        except Exception:
            failed += 1

    for chat in await get_served_chats():
        try:
            if reply_msg:
                await bot.send_message(chat["chat_id"], reply_msg)
            else:
                await bot.send_message(chat["chat_id"], text)
            sent_chats += 1
            await asyncio.sleep(0.15)
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + 1)
        except Exception:
            failed += 1

    await progress.edit(
        f"**✅ ʙʀᴏᴀᴅᴄᴀsᴛ ᴄᴏᴍᴘʟᴇᴛᴇᴅ**\n\n"
        f"**• ᴜsᴇʀs :** `{sent_users}`\n"
        f"**• ɢʀᴏᴜᴘs :** `{sent_chats}`\n"
        f"**• ꜰᴀɪʟᴇᴅ :** `{failed}`"
    )


@bot.on(events.NewMessage(pattern=r"^/leave(?:@\w+)?(?:\s|$)"))
async def leave_handler(event):
    if event.sender_id != OWNER_ID:
        return

    parts = event.text.split(maxsplit=1)
    target_id = event.chat_id
    if len(parts) > 1:
        try:
            target_id = int(parts[1].strip())
        except ValueError:
            return await event.reply("**• ɪɴᴠᴀʟɪᴅ ᴄʜᴀᴛ ɪᴅ.**")

    msg = await event.reply("**• ᴡᴀɪᴛ ʟᴇᴀᴠɪɴɢ...**")
    try:
        await bot(LeaveChannelRequest(target_id))
        if target_id != event.chat_id:
            await msg.edit("**• sᴜᴄᴄᴇssꜰᴜʟʟʏ ʟᴇꜰᴛ ᴛʜᴇ ɢʀᴏᴜᴘ.**")
    except Exception as e:
        await msg.edit(f"**• ᴇʀʀᴏʀ :** `{e}`")


@bot.on(events.NewMessage(pattern=r"^/restart(?:@\w+)?(?:\s|$)"))
async def restart_handler(event):
    if event.sender_id != OWNER_ID:
        return

    await event.reply("**• ᴡᴀɪᴛ ʀᴇsᴛᴀʀᴛɪɴɢ...**")
    try:
        await bot.disconnect()
    except Exception:
        pass
    os.execl(sys.executable, sys.executable, *sys.argv)


if __name__ == "__main__":
    LOGGER.info("Vion BanAll Bot Started Successfully..✅")
    bot.run_until_disconnected()