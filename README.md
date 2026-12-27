# 每日國際頭條

網站：https://sabrinana412.github.io/news_site/

## 怎麼修改

在 GitHub 點開檔案 → 右上角鉛筆圖示 → 修改 → Commit changes。存到 main 後會自動重新發布，約 1–3 分鐘後重新整理網站即可看到。

| 想改什麼 | 檔案 | 位置 |
|---|---|---|
| 網站標題 | settings.json | `title` |
| 主色、背景色 | settings.json | `color`、`background`（色碼，例如 `#8f1a3c`） |
| 中文標題字級 | settings.json | `fontSize` |
| 預設顯示模式 | settings.json | `defaultMode`：`both` 對照、`zh` 中文、`orig` 原文 |
| 每家抓幾則 | settings.json | `perFeed`（越多，DeepL 額度用得越快） |
| 新增或移除媒體 | settings.json | `feeds`，格式為 `"名稱": "RSS 網址"`；韓文媒體的名稱也要加進 `koreanSources` |
| 分類與關鍵字 | settings.json | `categories`，關鍵字用英文；同分時排前面的分類優先 |
| 更新時間 | .github/workflows/update.yml | `cron`，使用 UTC，台灣時間減 8 小時（`0 22 * * *` = 台灣 06:00） |
| 版面、按鈕、卡片樣式 | index.html | 最上方 `<style>` 區塊 |
| 同步設定 | firebase-config.js | Firebase 的四個值 |

settings.json 的格式要點：文字用英文雙引號；項目之間用英文逗號；最後一項後面不能有逗號。

## 改壞了怎麼辦

點開該檔案 → History → 選修改前的版本 → 複製內容貼回去。執行失敗時，到 Actions 點紅色那筆看錯誤訊息；網站會保留上一次成功的版本。
