
# Hemaura Insta + Facebook Auto - GitHub Actions
# 1 Reel roz - Post + Comment Reply + DM Reply

import os, requests, glob, time
from datetime import datetime

META_TOKEN = os.environ.get("META_TOKEN")
IG_ID = os.environ.get("IG_ID", "17841446130989746")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
GROQ_KEY = os.environ.get("GROQ_KEY")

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

def post_instagram_reel(video_url, caption):
    print("Instagram pe Reel post kar raha hu...")
    # Create container
    r = requests.post(f"https://graph.facebook.com/v21.0/{IG_ID}/media",
        data={"media_type": "REELS", "video_url": video_url, "caption": caption, "access_token": META_TOKEN})
    print(r.text)
    container_id = r.json().get("id")
    if not container_id:
        return None
    # Wait for processing
    for _ in range(10):
        s = requests.get(f"https://graph.facebook.com/v21.0/{container_id}?fields=status_code&access_token={META_TOKEN}").json()
        if s.get("status_code") == "FINISHED":
            break
        time.sleep(10)
    # Publish
    p = requests.post(f"https://graph.facebook.com/v21.0/{IG_ID}/media_publish",
        data={"creation_id": container_id, "access_token": META_TOKEN})
    print(p.text)
    return p.json().get("id")

def reply_comments():
    print("Comments check kar raha hu...")
    # Get recent media
    r = requests.get(f"https://graph.facebook.com/v21.0/{IG_ID}/media?fields=id,comments{{id,text,username,replies}}&limit=3&access_token={META_TOKEN}").json()
    for media in r.get("data", []):
        for c in media.get("comments", {}).get("data", []):
            if not c.get("replies", {}).get("data"):
                reply = make_reply(c.get("text", ""))
                print(f"Comment reply: {c.get('username')} - {reply}")
                requests.post(f"https://graph.facebook.com/v21.0/{c['id']}/replies",
                    data={"message": reply, "access_token": META_TOKEN})

def reply_dms():
    print("DM check kar raha hu...")
    # Instagram DM via Conversations - needs Page token, simplified: check comments only for now
    # DM auto-reply ke liye Webhook chahiye, GitHub se polling se karenge
    pass

files = sorted(glob.glob("*.mp4"))
if files:
    # GitHub me video ka public URL chahiye - isliye video ko pehle upload karna padega, ya Drive link use karna padega
    # Abhi ke liye caption se post ka test
    caption = make_caption()
    print(f"Caption: {caption}")
    print(f"Video file: {files[0]} - Isko Instagram pe post karne ke liye public URL chahiye, Drive ya Cloudinary link use karo")
    # Yaha video_url ko Drive public link se badalna hai
    # post_instagram_reel(video_url, caption)

# Har baar comments ka reply bhi karega
reply_comments()
reply_dms()
print("Ho gaya - Insta/Facebook Auto")
