import os
import re
import urllib.parse
import feedparser
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

SITES = [
    "irna.ir",
    "mehrnews.com",
    "isna.ir",
    "tasnimnews.ir",
    "tasnimnews.com",
    "farsnews.ir",
    "emdad.ir",
    "khabaronline.ir",
    "ilna.ir",
    "hamshahrionline.ir",
]

CATEGORIES = {
    "خیر و احسان": ["خیر", "نیکوکار", "احسان", "صدقه", "اهدا", "مردمی", "وقف"],
    "کمک معیشتی": ["معیشتی", "نیازمند", "سبد", "مددجو"],
    "جهیزیه و ازدواج": ["جهیزیه", "ازدواج", "نوعروس"],
    "مسکن": ["مسکن", "خانه"],
    "تحصیل": ["دانش‌آموز", "تحصیل", "مدرسه", "بورس"],
    "اشتغال": ["اشتغال", "کارآفرینی", "خوداشتغالی", "وام"],
}

def find_category(text):
    for name, words in CATEGORIES.items():
        for w in words:
            if w in text:
                return name
    return "سایر"

seen = set()
groups = {}
for site in SITES:
    query = "کمیته امداد site:" + site + " when:7d"
    url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(query) + "&hl=fa&gl=IR&ceid=IR:fa"
    try:
        feed = feedparser.parse(url)
    except Exception:
        continue
    for entry in feed.entries[:5]:
        title = entry.get("title", "")
        if not re.search("[\u0600-\u06FF]", title):
            continue
        link = entry.get("link", "")
        if link in seen:
            continue
        seen.add(link)
        cat = find_category(title)
        groups.setdefault(cat, []).append(title + "\n" + link)

if groups:
    text = ""
    for cat, items in groups.items():
        text += "📌 " + cat + "\n" + "\n\n".join(items) + "\n\n"
else:
    text = "امروز خبر تازه‌ای درباره کمیته امداد پیدا نشد."

for i in range(0, len(text), 4000):
    requests.post(
        "https://api.telegram.org/bot" + TOKEN + "/sendMessage",
        data={"chat_id": CHAT_ID, "text": text[i:i + 4000]},
    )
