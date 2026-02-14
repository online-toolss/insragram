"""
🤖 Instagram Group Chat Bot
Uses direct Instagram API with session cookie.

Features:
  - Welcomes new users who join the group
  - Sends periodic @everyone-style messages to encourage chatting
  - Auto-replies to common messages
"""

import requests
import os
import time
import random
import json
from dotenv import load_dotenv

# ─── Load Config ─────────────────────────────────
load_dotenv()

SESSION_ID = os.getenv("INSTAGRAM_SESSION_ID")

# 👇 Paste your group thread IDs here (run find_groups.py to get them)
GROUP_IDS = [
    # "1234567890123456789",
]

# ─── Timing Config ───────────────────────────────
CHECK_INTERVAL = (10, 20)          # Seconds between each inbox check
REPLY_DELAY = (5, 12)              # Seconds delay before replying
EVERYONE_MSG_INTERVAL = 3600       # Send @everyone message every 1 hour (3600 sec)

# ─── Messages ────────────────────────────────────
WELCOME_MESSAGES = [
    "Welcome to the group! 🎉👋",
    "Hey! Welcome aboard! 🙌",
    "Assalamu Alaikum! Welcome! 🌟",
    "Hi there! Glad you joined us! 😊",
]

EVERYONE_MESSAGES = [
    "Hey everyone! 👋 Let's keep the chat active! Drop a message! 💬🔥",
    "Yo! @everyone — Don't be shy, say something! 🗣️✨",
    "Group is too quiet! 🤫 Everyone come chat! Let's vibe! 💬🎉",
    "Hello everyone! 🌟 Share something interesting today! 🚀",
    "Hey guys! 👀 Active members rock! Drop your thoughts! 💭",
    "Reminder: This group is for chatting! Don't be a ghost 👻 Say hi! 👋",
]

SMART_REPLIES = {
    "greetings": {
        "keywords": ["hi", "hello", "hey", "hii", "hlo", "assalamu", "salam"],
        "replies": ["Hey 👋 Welcome!", "Hello! 😊", "Hi there! 👋", "Wa Alaikum Assalam! 🤝"],
    },
    "help": {
        "keywords": ["help", "help me"],
        "replies": ["How can I help you? 🤔", "Sure, what do you need? 😊"],
    },
    "thanks": {
        "keywords": ["thank", "thanks", "thx"],
        "replies": ["You're welcome! 😊", "No problem! 🤝", "Anytime! ✌️"],
    },
    "bye": {
        "keywords": ["bye", "goodbye", "see you"],
        "replies": ["See you later! 👋😊", "Bye bye! Take care! ✨"],
    },
}


# ─── API Helper Functions ────────────────────────
def create_session():
    """Create authenticated Instagram API session."""
    s = requests.Session()
    s.cookies.set("sessionid", SESSION_ID, domain=".instagram.com")
    s.headers.update({
        "User-Agent": "Instagram 269.0.0.18.75 Android (31/12.0; 480dpi; 1080x2400; Samsung; SM-G991B; samsung; exynos2100; en_US; 314070243)",
        "X-IG-App-ID": "936619743392459",
    })
    return s


def verify_login(session):
    """Verify session is valid and return user info."""
    resp = session.get("https://i.instagram.com/api/v1/accounts/current_user/?edit=true")
    if resp.status_code != 200:
        return None
    data = resp.json()
    return {
        "username": data["user"]["username"],
        "user_id": str(data["user"]["pk"]),
    }


def get_inbox(session):
    """Fetch DM inbox threads."""
    resp = session.get(
        "https://i.instagram.com/api/v1/direct_v2/inbox/",
        params={
            "visual_message_return_type": "unseen",
            "persistentBadging": "true",
            "limit": "20",
            "thread_message_limit": "10",
        }
    )
    if resp.status_code != 200:
        return None
    return resp.json().get("inbox", {}).get("threads", [])


def get_thread_messages(session, thread_id):
    """Fetch messages for a specific thread."""
    resp = session.get(
        f"https://i.instagram.com/api/v1/direct_v2/threads/{thread_id}/",
        params={"limit": "20"}
    )
    if resp.status_code != 200:
        return None
    return resp.json().get("thread", {})


def send_message(session, thread_id, text):
    """Send a text message to a thread."""
    resp = session.post(
        "https://i.instagram.com/api/v1/direct_v2/threads/broadcast/text/",
        data={
            "thread_ids": json.dumps([thread_id]),
            "text": text,
        }
    )
    return resp.status_code == 200


def smart_reply(text):
    """Generate a reply based on message content."""
    text_lower = text.lower()
    for category, data in SMART_REPLIES.items():
        if any(kw in text_lower for kw in data["keywords"]):
            return random.choice(data["replies"])
    return None


# ─── Main Bot Logic ──────────────────────────────
def main():
    session = create_session()

    # Verify login
    print("🔐 Verifying login...")
    user = verify_login(session)
    if not user:
        print("❌ Login failed! Update INSTAGRAM_SESSION_ID in .env")
        print("   Chrome → F12 → Application → Cookies → sessionid")
        return

    print(f"✅ Logged in as: {user['username']} (ID: {user['user_id']})")
    my_user_id = user["user_id"]

    if not GROUP_IDS:
        print("\n⚠️  No GROUP_IDS configured!")
        print("   Run 'python find_groups.py' first to find your group thread IDs.")
        print("   Then add them to the GROUP_IDS list in this file.")
        return

    print(f"👀 Monitoring {len(GROUP_IDS)} group(s)...")
    print("Press Ctrl+C to stop.\n")

    welcomed_users = set()       # Users we've already welcomed
    replied_messages = set()     # Message IDs we've already processed
    last_everyone_msg = {}       # Track last @everyone message per group

    while True:
        try:
            threads = get_inbox(session)

            if threads is None:
                print("⚠️ Failed to fetch inbox, retrying...")
                time.sleep(30)
                continue

            for thread in threads:
                thread_id = thread.get("thread_id", "")

                # Only monitor configured groups
                if thread_id not in GROUP_IDS:
                    continue

                users = thread.get("users", [])
                member_count = len(users) + 1

                # Skip non-group chats
                if member_count < 3:
                    continue

                messages = thread.get("items", [])

                for msg in messages:
                    msg_id = msg.get("item_id", "")

                    # Skip already processed
                    if msg_id in replied_messages:
                        continue

                    sender_id = str(msg.get("user_id", ""))

                    # Skip our own messages
                    if sender_id == my_user_id:
                        replied_messages.add(msg_id)
                        continue

                    # Welcome new users
                    if sender_id not in welcomed_users:
                        welcome = random.choice(WELCOME_MESSAGES)
                        delay = random.randint(*REPLY_DELAY)
                        print(f"👋 Welcoming user {sender_id} (delay: {delay}s)")
                        time.sleep(delay)
                        if send_message(session, thread_id, welcome):
                            print(f"   ✅ Sent: {welcome}")
                        else:
                            print(f"   ❌ Failed to send welcome")
                        welcomed_users.add(sender_id)

                    # Smart reply
                    msg_text = msg.get("text", "") or ""
                    if msg_text:
                        reply = smart_reply(msg_text)
                        if reply:
                            delay = random.randint(*REPLY_DELAY)
                            print(f"💬 Replying to '{msg_text[:30]}' → '{reply}' (delay: {delay}s)")
                            time.sleep(delay)
                            if send_message(session, thread_id, reply):
                                print(f"   ✅ Sent")
                            else:
                                print(f"   ❌ Failed")

                    replied_messages.add(msg_id)

                # ─── @Everyone periodic message ──────────
                now = time.time()
                last_sent = last_everyone_msg.get(thread_id, 0)

                if now - last_sent >= EVERYONE_MSG_INTERVAL:
                    everyone_msg = random.choice(EVERYONE_MESSAGES)
                    delay = random.randint(3, 8)
                    print(f"\n📢 Sending @everyone message to group {thread_id} (delay: {delay}s)")
                    time.sleep(delay)
                    if send_message(session, thread_id, everyone_msg):
                        print(f"   ✅ Sent: {everyone_msg}")
                        last_everyone_msg[thread_id] = now
                    else:
                        print(f"   ❌ Failed to send")

            # Wait before next check
            wait = random.randint(*CHECK_INTERVAL)
            print(f"⏳ Next check in {wait}s...")
            time.sleep(wait)

        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user.")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print("⏳ Retrying in 30s...")
            time.sleep(30)


if __name__ == "__main__":
    main()
