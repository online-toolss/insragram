"""
📋 Find Group Thread IDs
Uses instagrapi with pre-login flow and challenge handler.
Last attempt to bypass 4415001.
"""

from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired
from dotenv import load_dotenv
import os
import json

load_dotenv()

USERNAME = os.getenv("INSTAGRAM_USERNAME")
PASSWORD = os.getenv("INSTAGRAM_PASSWORD")
SESSION_ID = os.getenv("INSTAGRAM_SESSION_ID")
SESSION_FILE = "session.json"

def challenge_handler(username, choice):
    """Handle Instagram challenge by asking user for code."""
    code = input(f"📱 Instagram sent verification code via {choice}. Enter code: ")
    return code

print("=" * 50)
print("🔐 Instagram DM Bot - Login & Find Groups")
print("=" * 50)

# Method 1: Try instagrapi with session cookie injection
print("\n📌 Method 1: instagrapi with session cookie...")
try:
    cl = Client()
    cl.delay_range = [1, 3]

    # Inject session cookie
    cl.set_settings({
        "authorization_data": {
            "ds_user_id": SESSION_ID.split("%3A")[0] if "%3A" in SESSION_ID else "",
            "sessionid": SESSION_ID,
        }
    })

    # Set the session cookie directly
    cl.set_user_agent("Instagram 269.0.0.18.75 Android (31/12.0; 480dpi; 1080x2400; Samsung; SM-G991B; samsung; exynos2100; en_US; 314070243)")

    try:
        cl.login_by_sessionid(SESSION_ID)
        print(f"✅ Logged in via session: {cl.username}")
    except Exception as e:
        print(f"⚠️ Session login failed: {e}")
        print("   Trying username/password...")
        cl = Client()
        cl.challenge_code_handler = challenge_handler
        cl.login(USERNAME, PASSWORD)
        cl.dump_settings(SESSION_FILE)
        print(f"✅ Logged in as: {cl.username}")

    # Try to get threads
    print("\n📨 Fetching direct threads...")
    try:
        threads = cl.direct_threads(amount=10)
        print(f"✅ Found {len(threads)} threads!\n")

        for t in threads:
            member_count = len(t.users) + 1
            thread_type = "👥 GROUP" if member_count >= 3 else "💬 DM"
            usernames = [u.username for u in t.users]

            print(f"{thread_type}")
            print(f"  Thread ID : {t.id}")
            print(f"  Title     : {t.thread_title or '(no title)'}")
            print(f"  Members   : {member_count} ({', '.join(usernames)})")
            print(f"  {'─' * 40}")

        print("\n✅ Copy the GROUP Thread IDs and paste into GROUP_IDS in bot.py")

    except Exception as e:
        print(f"❌ Failed to fetch threads: {e}")
        print(f"   Error type: {type(e).__name__}")

        # Fallback: try to send a message to self to "activate" DM
        print("\n🔄 Trying to activate DM by sending self-message...")
        try:
            cl.direct_send("test", user_ids=[cl.user_id])
            print("✅ Self-message sent! Trying inbox again...")
            threads = cl.direct_threads(amount=10)
            print(f"✅ Found {len(threads)} threads!")
            for t in threads:
                print(f"  ID: {t.id} | Users: {[u.username for u in t.users]}")
        except Exception as e2:
            print(f"❌ Still failed: {e2}")

except Exception as e:
    print(f"❌ Method 1 failed: {e}")

# Method 2: Try with fresh login + pre_login_flow
print("\n" + "=" * 50)
print("📌 Method 2: Fresh login with pre_login_flow...")
try:
    cl2 = Client()
    cl2.challenge_code_handler = challenge_handler
    cl2.delay_range = [1, 3]

    # Delete old session
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)

    cl2.login(USERNAME, PASSWORD)
    cl2.dump_settings(SESSION_FILE)
    print(f"✅ Logged in as: {cl2.username}")

    threads = cl2.direct_threads(amount=10)
    print(f"✅ Found {len(threads)} threads!")
    for t in threads:
        member_count = len(t.users) + 1
        thread_type = "👥 GROUP" if member_count >= 3 else "💬 DM"
        print(f"  {thread_type} ID: {t.id} | Members: {[u.username for u in t.users]}")

except Exception as e:
    print(f"❌ Method 2 failed: {e}")

print("\n" + "=" * 50)
print("Done!")
