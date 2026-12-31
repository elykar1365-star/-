import os
import re
import urllib.parse
import feedparser
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

QUERY = "کمیته امداد"
URL = "https://news.google.com/rss/search?q=" + urllib.parse.quote(QUERY) + "&hl=fa&gl=IR&ceid=IR:fa"

CATEGORIES = {
    "کمک معیشتی": ["معیشتی", "کمک", "نیازمند", "سبد"],
    "جهیزیه و ازدواج": ["جهیزیه", "ازدواج", "عروس"],
    "مسکن": ["مسکن", "خانه", "ساخت"],
    "صدقات و مردمی": ["صدقه", "نیکوکار", "اهدا", "مردمی"],
    "تحصیل": ["دانش‌آموز", "تحصیل", "مدرسه", "بورس"],
}

def find_category(title):
    for name, words in CATEGORIES.items():
        for w in words:
            if w in title:
                return name
    return "سایر"

feed = feedparser.parse(URL)
groups = {}
for entry in feed.entries[:30]:
    if not re.search("[\u0600-\u06FF]", entry.title):
        continue
    cat = find_category(entry.title)
    summary = re.sub("<[^>]+>", "", entry.get("summary", ""))[:150]
    groups.setdefault(cat, []).append(entry.title + "\n" + summary + "\n" + entry.link)

if groups:
    text = ""
    for cat, items in groups.items():
        text += "📌 " + cat + "\n" + "\n\n".join(items) + "\n\n"
else:
    text = "امروز خبر تازه‌ای پیدا نشد."

for i in range(0, len(text), 4000):
    requests.post(
        "https://api.telegram.org/bot" + TOKEN + "/sendMessage",
        data={"chat_id": CHAT_ID, "text": text[i:i + 4000]},
    )
