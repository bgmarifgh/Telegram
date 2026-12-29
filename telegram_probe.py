"""Read-only Telegram private-channel metadata probe."""
import asyncio
import getpass
import json
import os
from pathlib import Path

from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.utils import get_display_name

SESSION = Path("bgmcloud_telegram_session")


def human_size(value):
    if value is None:
        return "unknown"
    units = ("B", "KB", "MB", "GB", "TB")
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024


async def main():
    print("\nBGMCloud · Telegram read-only connection test")
    print("Reads metadata only. No media is downloaded.\n")

    api_id = int(os.environ.get("TG_API_ID") or input("Telegram API ID: ").strip())
    api_hash = os.environ.get("TG_API_HASH") or getpass.getpass("Telegram API hash (hidden): ").strip()
    phone = os.environ.get("TG_PHONE") or input("Telegram phone number (+country code): ").strip()

    client = TelegramClient(str(SESSION), api_id, api_hash)
    await client.connect()
    try:
        if not await client.is_user_authorized():
            await client.send_code_request(phone)
            code = getpass.getpass("Telegram login code (hidden): ").strip()
            try:
                await client.sign_in(phone=phone, code=code)
            except SessionPasswordNeededError:
                password = getpass.getpass("Telegram 2-step verification password (hidden): ")
                await client.sign_in(password=password)

        me = await client.get_me()
        print(f"\nAuthenticated as: {get_display_name(me)}")
        dialogs = []
        async for dialog in client.iter_dialogs():
            if dialog.is_channel:
                dialogs.append(dialog)

        if not dialogs:
            print("No channels found in this Telegram account.")
            return

        print("\nChannels available to this account:")
        for index, dialog in enumerate(dialogs, 1):
            print(f"{index}. {dialog.name} (id: {dialog.id})")

        selected = input("\nEnter the number of the private source channel: ").strip()
        if not selected.isdigit() or not 1 <= int(selected) <= len(dialogs):
            print("Invalid selection; stopping without changing anything.")
            return

        dialog = dialogs[int(selected) - 1]
        print(f"\nReading up to 5 recent message records from: {dialog.name}")
        records = []
        async for message in client.iter_messages(dialog.entity, limit=5):
            media = message.media
            document = getattr(media, "document", None) if media else None
            photo = getattr(media, "photo", None) if media else None
            filename = mime_type = size = None

            if document:
                mime_type = document.mime_type
                size = document.size
                for attribute in document.attributes:
                    if getattr(attribute, "file_name", None):
                        filename = attribute.file_name
                        break
            elif photo:
                mime_type = "image/jpeg"
                size = getattr(photo, "size", None)

            records.append({
                "message_id": message.id,
                "date": message.date.isoformat() if message.date else None,
                "has_media": bool(media),
                "filename": filename,
                "mime_type": mime_type,
                "size_bytes": size,
                "size_human": human_size(size),
            })

        print("\nMetadata result:")
        print(json.dumps(records, indent=2, ensure_ascii=False))
        print("\nPASS: Telegram authenticated and channel metadata read.")
        print("No media files were downloaded.")
        print(f"Session saved locally at: {SESSION}.session (keep it private)")
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
