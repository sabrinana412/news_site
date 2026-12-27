import os, json, re, datetime, feedparser, deepl

FEEDS = {
    "BBC": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "CNN": "https://news.google.com/rss/search?q=site:cnn.com/*/*/*/world+when:2d&hl=en-US&gl=US&ceid=US:en",  # CNN 官方 RSS 已停更，改用 Google News
    "연합뉴스": "https://www.yna.co.kr/rss/international.xml",
}
PER_FEED = 12
translator = deepl.DeepLClient(os.environ["DEEPL_API_KEY"].strip())
translator.get_usage()  # 金鑰錯誤時直接停止並顯示失敗

# 已翻譯過的新聞直接沿用，節省 DeepL 額度
try:
    OLD = {i["id"]: i for i in json.load(open("data/news.json", encoding="utf-8"))["items"]}
except Exception:
    OLD = {}
failed = 0

# 分類關鍵字（以英文譯文比對，依序判定，先命中者優先）
CATEGORIES = [
    ("軍事安全", ["military","missile","troops","army","war","attack","strike","drone","nuclear","defense","defence","navy","ceasefire","weapon"]),
    ("外交", ["diplomat","summit","foreign minister","embassy","talks","sanction","treaty","bilateral","united nations","nato","envoy","visit"]),
    ("經貿", ["trade","tariff","economy","economic","market","stock","inflation","bank","export","import","investment","oil","currency","gdp","price"]),
    ("政治", ["election","president","prime minister","parliament","government","vote","party","opposition","impeach","court","law","protest"]),
    ("科技", ["ai","technology","tech","chip","semiconductor","cyber","space","satellite"]),
    ("社會", ["police","killed","dead","fire","earthquake","flood","storm","climate","health","disease","crime","school"]),
]

def classify(text):
    t = " " + text.lower() + " "
    for name, kws in CATEGORIES:
        if any(re.search(r"\b" + re.escape(k.strip()) + r"s?\b", t) for k in kws):
            return name
    return "其他"

def tr(text, lang):
    global failed
    if not text: return ""
    try:
        return translator.translate_text(text, target_lang=lang).text
    except Exception as e:
        failed += 1; print("translate error:", e); return text

def clean(s): return re.sub(r"<[^>]+>", "", s or "").strip()

items = []
for src, url in FEEDS.items():
    entries = feedparser.parse(url).entries
    print(src, len(entries))
    if src == "CNN":
        entries = sorted(entries, key=lambda e: tuple(e.get("published_parsed") or ()), reverse=True)
    for e in entries[:PER_FEED]:
        title, summ = clean(e.get("title")), clean(e.get("summary"))[:400]
        if src == "CNN":  # Google News 只提供標題
            title, summ = re.sub(r"\s+-\s+CNN.*$", "", title), ""
        old = OLD.get(e.get("link"))
        if old and not old.get("retry") and old["orig_title"] == title and old["orig_summary"] == summ:
            items.append(old); continue
        before = failed
        is_ko = src == "연합뉴스"
        en_t = tr(title, "EN-US") if is_ko else title
        en_s = tr(summ, "EN-US") if is_ko else summ
        items.append({
            "id": e.get("link"), "source": src, "link": e.get("link"),
            "published": e.get("published", ""),
            "orig_title": title, "orig_summary": summ,
            "en_title": en_t, "en_summary": en_s,
            "zh_title": tr(title, "ZH-HANT"), "zh_summary": tr(summ, "ZH-HANT"),
            "category": classify(en_t + " " + en_s),
        })
        if failed > before: items[-1]["retry"] = True

os.makedirs("data", exist_ok=True)
json.dump({"updated": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M"),
           "items": items}, open("data/news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(items), "| DeepL usage:", translator.get_usage())
if failed: print("::warning::有", failed, "段翻譯失敗，請檢查 DeepL 額度")
