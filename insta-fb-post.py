# Hemaura Insta + 【entity-Facebook¦canonical_name=Facebook】 Auto - Updated - VIDEO_URLS se
import os, requests, time
from datetime import datetime, timezone

META_TOKEN = os.environ.get("META_TOKEN")
IG_ID = os.environ.get("IG_ID", "17841446130989746")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
GROQ_KEY = os.environ.get("GROQ_KEY")
VIDEO_URLS = os.environ.get("VIDEO_URLS", "")

def make_caption():
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            json={"model": "llama-3.3-70b-versatile",
                  "messages": [{"role": "user", "content": "Hemaura Ayurvedic natural product ke liye Instagram ke liye 1 viral caption banao Hinglish me, 2 line, emojis, 5 hashtags. Claim ya lab tested word mat use karna. Sirf caption do."}]},
            timeout=30)
        return r.json()["choices"][0]["message"]["content"]
    except:
        return "Hemaura ka Natural Ayurvedic Powder ✨\n\nTraditionally used for natural hair care.\n\n#Hemaura #Ayurvedic #Natural #HairCare #Organic"

def make_reply(comment):
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            json={"model": "llama-3.3-70b-versatile",
                  "messages": [{"role": "user", "content": f"Hemaura brand ke Instagram comment ka reply banao, respectful Hinglish me, 1 line, emoji ke saath. Comment: {comment}"}]},
            timeout=30)
        return r.json()["choices"][0]["message"]["content"]
    except:
        return "Thank you so much! 💚 Hemaura ko support karne ke liye dhanyavaad!"

def drive_to_direct(url):
    if "/d/" in url:
        fid = url.split("/d/")[1].split("/")[0]
        return f"https://drive.google.com/uc?export=download&id={fid}"
    return url

urls = [u.strip() for u in VIDEO_URLS.splitlines() if u.strip()]
if urls:
    day = datetime.now(timezone.utc).timetuple().tm_yday
    idx = day % len(urls)
    video_url = drive_to_direct(urls[idx])
    caption = make_caption()
    print(f"Aaj {day} din, video {idx+1} / {len(urls)}: {video_url}")
    print(f"Caption: {caption}")
    print("Instagram pe Reel post kar raha hu...")
    r = requests.post(f"https://graph.facebook.com/v21.0/{IG_ID}/media",
        data={"media_type": "REELS", "video_url": video_url, "caption": caption, "access_token": META_TOKEN})
    print(r.text)
    cid = r.json().get("id")
    if cid:
        for _ in range(12):
            s = requests.get(f"https://graph.facebook.com/v21.0/{cid}?fields=status_code&access_token={META_TOKEN}").json()
            if s.get("status_code") == "FINISHED":
                break
            time.sleep(10)
        p = requests.post(f"https://graph.facebook.com/v21.0/{IG_ID}/media_publish",
            data={"creation_id": cid, "access_token": META_TOKEN})
        print(p.text)
else:
    print("VIDEO_URLS nahi mila, sirf comments reply kar raha hu")

print("Comments check kar raha hu...")
try:
    r = requests.get(f"https://graph.facebook.com/v21.0/{IG_ID}/media?fields=id,comments{{id,text,username,replies}}&limit=3&access_token={META_TOKEN}").json()
    for media in r.get("data", []):
        for c in media.get("comments", {}).get("data", []):
            if not c.get("replies", {}).get("data"):
                reply = make_reply(c.get("text", ""))
                print(f"Reply to {c.get('username')}: {reply}")
                requests.post(f"https://graph.facebook.com/v21.0/{c['id']}/replies",
                    data={"message": reply, "access_token": META_TOKEN})
except Exception as e:
    print(f"Comments error: {e}")

print("Ho gaya - Insta/Facebook Auto")
