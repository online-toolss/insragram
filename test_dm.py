"""Quick DM test with session cookie only."""
import requests, os
from dotenv import load_dotenv
load_dotenv()

SESSION_ID = os.getenv("INSTAGRAM_SESSION_ID")
s = requests.Session()
s.cookies.set("sessionid", SESSION_ID, domain=".instagram.com")
s.headers.update({
    "User-Agent": "Instagram 269.0.0.18.75 Android (31/12.0; 480dpi; 1080x2400; Samsung; SM-G991B; samsung; exynos2100; en_US; 314070243)",
    "X-IG-App-ID": "936619743392459",
})

print("Testing DM inbox...")
r = s.get("https://i.instagram.com/api/v1/direct_v2/inbox/", params={"limit": "10"})
print(f"Status: {r.status_code}")
print(f"Response: {r.text[:500]}")
