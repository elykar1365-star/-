import os
import re
import feedparser
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

FEEDS = [
    "https://www.mehrnews.com/rss",
    "https://www.irna.ir/rss",
    "https://www.irna.ir/rss?tp=32",
    "https://news.emdad.ir/rss",
]

MUST_HAVE = ["کمیته امداد", "امداد امام"]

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
for url in FEEDS:
    try:
        feed = feedparser.parse(url)
    except Exception:
        continue
    for entry in feed.entries:
        title = entry.get("title", "")
        summary = re.sub("<[^>]+>", "", entry.get("summary", ""))
        body = title + " " + summary
        if not any(k in body for k in MUST_HAVE):
            continue
        link = entry.get("link", "")
        if link in seen:
            continue
        seen.add(link)
        cat = find_category(body)
        groups.setdefault(cat, []).append(title + "\n" + summary[:150] + "\n" + link)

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
