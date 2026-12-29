# 時序紀行 CHRONICLE ZERO

水江結菜的長篇小說《時序紀行》作品網站：第一至二十五章全文，英文版第一至五章、角色、世界觀、PV 與主題曲。

網址：https://akagi4230.github.io/chronicle-zero/

## 結構

- `index.html`、`characters.html`、`world.html`、`media.html`、`read/`、`assets/`：網站本體，GitHub Pages 從 main 的根目錄發布
- `content/novel.json`：小說正文（不含創作者附錄）
- `content/data.py`：章節介紹、角色、世界觀文案與每章配色
- `content/en/`：英文版文案、角色介紹與第一至五章正文（逐段對齊中文）
- `content/comic/`：漫畫每一話的分鏡與台詞；圖放在 `assets/img/comic/`，由 `tools/build_comic.py` 排成頁面
- `content/lyrics.md`：片頭曲與片尾曲歌詞
- `tools/build.py`：把 `content/` 產生成網頁（英文版由 `tools/build_en.py` 產生到 `en/`）

## 修改內容

改好 `content/` 之後執行：

```sh
python3 tools/build.py
```

只需要 Python 3，不用安裝其他套件。預覽：`python3 -m http.server`

影像、配音與歌曲以 AI 工具製作。
