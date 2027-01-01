import os
import re
import time
from datetime import datetime, timedelta
import feedparser
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

FEED = "https://news.emdad.ir/rss"

CATEGORIES = {
    "خیر و احسان": ["خیر", "نیکوکار", "احسان", "صدقه", "اهدا", "مردمی", "وقف", "پویش"],
    "کمک معیشتی": ["معیشتی", "نیازمند", "سبد", "مددجو", "مستمری", "یارانه"],
    "جهیزیه و ازدواج": ["جهیزیه", "ازدواج", "نوعروس", "زوج"],
    "مسکن": ["مسکن", "خانه", "بازسازی"],
    "تحصیل": ["دانش‌آموز", "تحصیل", "مدرسه", "بورس", "دانشجو"],
    "اشتغال": ["اشتغال", "کارآفرینی", "خوداشتغالی", "وام", "توانمندسازی"],
}

def find_category(text):
    for name, words in CATEGORIES.items():
        for w in words:
            if w in text:
                return name
    return "سایر"

def fetch(url):
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        return feedparser.parse(r.content)
    except Exception:
        return None

feed = fetch(FEED)
limit = datetime.utcnow() - timedelta(days=1)
groups = {}
if feed is not None:
    for entry in feed.entries:
        published = entry.get("published_parsed")
        if published and datetime.utcfromtimestamp(time.mktime(published)) < limit:
            continue
        title = entry.get("title", "")
        summary = re.sub("<[^>]+>", "", entry.get("summary", ""))
        cat = find_category(title + " " + summary)
        groups.setdefault(cat, []).append(title + "\n" + summary[:150] + "\n" + entry.get("link", ""))

if groups:
    text = ""
    for cat, items in groups.items():
        text += "📌 " + cat + "\n" + "\n\n".join(items) + "\n\n"
else:
    text = "در یک روز اخیر خبر تازه‌ای در سایت کمیته امداد منتشر نشد."

for i in range(0, len(text), 4000):
    requests.post(
        "https://api.telegram.org/bot" + TOKEN + "/sendMessage",
        data={"chat_id": CHAT_ID, "text": text[i:i + 4000]},
        timeout=20,
    )
