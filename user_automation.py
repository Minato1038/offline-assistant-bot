import os
import time
import logging
from telethon import TelegramClient, events

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION = os.environ["SESSION_STRING"]

client = TelegramClient(
    "personal_session",
    API_ID,
    API_HASH
)

cooldowns = {}

@client.on(events.NewMessage(incoming=True))
async def auto_reply(event):
    if event.is_private:
        sender_id = event.sender_id
        now = time.time()

        if now - cooldowns.get(sender_id, 0) >= 600:
            await event.reply(
                "My master is currently offline. "
                "You can wait and message later. Stay tuned!"
            )
            cooldowns[sender_id] = now

async def main():
    await client.start()
    print("Personal account automation is running.")
    await client.run_until_disconnected()

with client:
    client.loop.run_until_complete(main())
