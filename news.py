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
    "https://www.hamshahrionline.ir/rss",
    "https://news.emdad.ir/rss",
    "https://www.isna.ir/rss",
    "https://www.farsnews.ir/rss",
    "https://www.tasnimnews.ir/fa/rss",
    "https://www.ilna.ir/rss",
]

MUST_HAVE = ["کمیته امداد", "امداد امام", "مددجو", "خیرین", "نیکوکار", "موکب خیر", "صدقه", "احسان"]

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

def fetch(url):
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        return feedparser.parse(r.content)
    except Exception:
        return None

seen = set()
groups = {}
for url in FEEDS:
    feed = fetch(url)
    if feed is None:
        continue
    site_count = 0
    for entry in feed.entries:
        if site_count >= 4:
            break
        title = entry.get("title", "")
        summary = re.sub("<[^>]+>", "", entry.get("summary", ""))
        body = title + " " + summary
        if not any(k in body for k in MUST_HAVE):
            continue
        link = entry.get("link", "")
        if link in seen or title in seen:
            continue
        seen.add(link)
        seen.add(title)
        site_count += 1
        cat = find_category(body)
        groups.setdefault(cat, []).append(title + "\n" + summary[:150] + "\n" + link)

if groups:
    text = ""
    for cat, items in groups.items():
        text += "📌 " + cat + "\n" + "\n\n".join(items) + "\n\n"
else:
    text = "امروز خبر تازه‌ای درباره کمیته امداد و خیر و احسان پیدا نشد."

for i in range(0, len(text), 4000):
    requests.post(
        "https://api.telegram.org/bot" + TOKEN + "/sendMessage",
        data={"chat_id": CHAT_ID, "text": text[i:i + 4000]},
        timeout=20,
    )
