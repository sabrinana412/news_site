import os, json, re, datetime, feedparser, deepl

# 新聞來源、則數、分類關鍵字都在 settings.json 調整
S = json.load(open("settings.json", encoding="utf-8"))

translator = deepl.DeepLClient(os.environ["DEEPL_API_KEY"].strip())
translator.get_usage()  # 金鑰錯誤時直接停止並顯示失敗

# 已翻譯過的新聞直接沿用，節省 DeepL 額度
try:
    OLD = {i["id"]: i for i in json.load(open("data/news.json", encoding="utf-8"))["items"]}
except Exception:
    OLD = {}
failed = 0

def hits(text, kws):
    n = 0
    for k in kws:
        # 全大寫的關鍵字（UN、AI）要求大小寫相同，避免誤判人名
        flags = 0 if k.isupper() else re.I
        n += bool(re.search(r"\b" + re.escape(k) + r"s?\b", text, flags))
    return n

def classify(title, summary):
    """標題命中算 2 分，摘要算 1 分；同分時以 settings.json 中較前面的分類為準"""
    summary = re.sub(r"^\([^)]*Yonhap[^)]*\)[^=]*=\s*", "", summary)
    best, score = "其他", 0
    for name, kws in S["categories"].items():
        n = 2 * hits(title, kws) + hits(summary, kws)
        if n > score: best, score = name, n
    return best

def tr(text, lang):
    global failed
    if not text: return ""
    try:
        return translator.translate_text(text, target_lang=lang).text
    except Exception as e:
        failed += 1; print("translate error:", e); return text

def clean(s): return re.sub(r"<[^>]+>", "", s or "").strip()

items = []
for src, url in S["feeds"].items():
    entries = feedparser.parse(url).entries
    print(src, len(entries))
    if not entries: print("::warning::", src, "沒有抓到新聞，請檢查 RSS 網址")
    google = "news.google.com" in url
    if google:
        entries = sorted(entries, key=lambda e: tuple(e.get("published_parsed") or ()), reverse=True)
    for e in entries[:S["perFeed"]]:
        title, summ = clean(e.get("title")), clean(e.get("summary"))[:400]
        if google:  # Google News 只提供標題，結尾會加上媒體名稱
            title, summ = re.sub(r"\s+-\s+[^-]+$", "", title), ""
        old = OLD.get(e.get("link"))
        if old and not old.get("retry") and old["orig_title"] == title and old["orig_summary"] == summ:
            old["category"] = classify(old["en_title"], old["en_summary"])
            items.append(old); continue
        before = failed
        is_ko = src in S["koreanSources"]
        en_t = tr(title, "EN-US") if is_ko else title
        en_s = tr(summ, "EN-US") if is_ko else summ
        items.append({
            "id": e.get("link"), "source": src, "link": e.get("link"),
            "published": e.get("published", ""),
            "orig_title": title, "orig_summary": summ,
            "en_title": en_t, "en_summary": en_s,
            "zh_title": tr(title, "ZH-HANT"), "zh_summary": tr(summ, "ZH-HANT"),
            "category": classify(en_t, en_s),
        })
        if failed > before: items[-1]["retry"] = True

os.makedirs("data", exist_ok=True)
json.dump({"updated": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M"),
           "items": items}, open("data/news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(items), "| DeepL usage:", translator.get_usage())
if failed: print("::warning::有", failed, "段翻譯失敗，請檢查 DeepL 額度")
