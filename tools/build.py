#!/usr/bin/env python3
"""把 content/ 的文案與正文產生成靜態網頁（輸出在儲存庫根目錄，GitHub Pages 從這裡發布）。用法：python3 tools/build.py"""
import json
import re
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
import data as D  # noqa: E402
import build_en  # noqa: E402

OUT = ROOT
NOVEL = json.loads((ROOT / "content/novel.json").read_text("utf-8"))
CUR = ' aria-current="page"'
FONTS = ("https://fonts.googleapis.com/css2?family=Cinzel:wght@500&family=Noto+Sans+TC:wght@400;500;700"
         "&family=Noto+Serif+TC:wght@400;600;900&display=swap")

EN_FONTS = FONTS.replace("css2?", "css2?family=Noto+Serif:wght@400;600;900&family=Noto+Sans:wght@400;500;700&")

ZH = dict(skip="跳到內容", brand="時序紀行", menu="主選單", top="回頁首", motto="我們守護時間，卻不擁有未來。",
          credit="《時序紀行 CHRONICLE ZERO》原作 水江結菜。影像、配音與歌曲以 AI 工具製作。故事中的歷史事件與人物經過架空改編。")
EN = dict(skip="Skip to content", brand="CHRONICLE ZERO", menu="Main menu", top="Back to top",
          motto="We guard time, yet the future is not ours to own.",
          credit='<span lang="zh-Hant">《時序紀行 CHRONICLE ZERO》</span> by <span lang="zh-Hant">水江結菜</span>, originally written in Traditional Chinese. '
                 "Images, voices and songs were made with AI tools. The historical events and figures in the story are fictionalized.")
EN_NAV = dict(story="Story", cast="Characters", world="World", gallery="Art", media="Media")


def check_quotes():
    """角色台詞必須真的出自標示的那一章。"""
    people = D.LEADS + [p for g in D.GROUPS for p in g[3]] + [p for g in D.LATER for p in g[1]]
    quotes = [p["quote"] for p in people if p.get("quote")]
    for ch, text in quotes:
        body = "".join(p for s in NOVEL[ch - 1]["sections"] for p in s["p"])
        assert text in body, f"第{ch}章找不到台詞：{text}"


def page(path, title, desc, body, active="", depth=0, cls="", style="", script="", og="assets/img/og.jpg", lang="zh-Hant"):
    up = "../" * depth
    nav = [("index.html#route", "故事", "story"), ("characters.html", "角色", "cast"),
           ("world.html", "世界", "world"), ("gallery.html", "插圖", "gallery"), ("media.html", "影音", "media")]
    links = "".join(f'<a href="{up}{h}"{CUR if k == active else ""}>{t}</a>' for h, t, k in nav)
    if lang == "en":
        links = "".join(f'<a href="{up[3:]}{h}"{CUR if k == active else ""}>{EN_NAV[k]}</a>' for h, t, k in nav)
    # 另一個語言的同一頁；還沒翻譯的章節連到英文版的目錄
    m = re.search(r"read/ch(\d+)", path)
    other = path[3:] if lang == "en" else "en/index.html#route" if m and int(m[1]) > build_en.N_EN else f"en/{path}"
    switch = (f'<a class="lang" href="{up}{other}" lang="zh-Hant" hreflang="zh-Hant">中文</a>' if lang == "en"
              else f'<a class="lang" href="{up}{other}" lang="en" hreflang="en" aria-label="English version">EN</a>')
    clean = lambda x: D.SITE + re.sub(r"index\.html$", "", x)
    url = clean(path)
    alt = "" if "#" in other else (f'<link rel="alternate" hreflang="{lang}" href="{url}">\n'
                                   f'<link rel="alternate" hreflang="{"zh-Hant" if lang == "en" else "en"}" href="{clean(other)}">\n')
    t = EN if lang == "en" else ZH
    root = up[3:] if lang == "en" else up
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D.SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/img/mark.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{EN_FONTS if lang == "en" else FONTS}">
<link rel="stylesheet" href="{up}assets/css/site.css">
{alt}{script}</head>
<body class="{cls}"{f' style="{style}"' if style else ""}>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top">
<a class="brand" href="{root}index.html"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M12 4.5v2M12 17.5v2M4.5 12h2M17.5 12h2"/></svg><span>{t["brand"]}</span></a>
<nav aria-label="{t["menu"]}">{links}{switch}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
<p><a class="totop" href="#top">{t["top"]}</a></p>
<p class="motto">{t["motto"]}<span lang="la">Tempus custodimus, futurum non possidemus.</span></p>
<p>{t["credit"]}</p>
</footer>
<script src="{up}assets/js/site.js" defer></script>
</body>
</html>
"""
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, "utf-8")


# ── 世界地圖與章節 ────────────────────────────────────
def cn(n):
    d = "零一二三四五六七八九"
    return (("" if n < 20 else d[n // 10]) + "十" + (d[n % 10] if n % 10 else "")) if n >= 10 else d[n]


def has_cover(k):
    return (ROOT / f"assets/img/cover/{k}.webp").exists()


def atlas(up="", spots=None, parts=None, stops=None, t=None):
    """章節列表和世界地圖。stops 可以只給前幾章（英文版）。點開一章，地圖就移到那一章去過的地方。"""
    spots = spots or {k: v[0] for k, v in D.SPOTS.items()}
    stops = stops or [dict(href=f"read/ch{i:02d}.html", no=n["no"], title=n["title"], when=c["when"], where=c["where"], blurb=c["blurb"])
                      for i, (n, c) in enumerate(zip(NOVEL, D.CHAPTERS), 1)]
    n_ch = len(stops)
    parts = parts or [(a, min(b, n_ch), n, title, k, d, f"第{cn(a)}到{cn(b)}章" if b <= n_ch else f"第{cn(a)}章起")
                      for a, b, n, title, k, d in D.PARTS if a <= n_ch]
    t = t or dict(read="讀這一章", world="看整個世界", mine="予辰的行程", other="同一時間的其他地方", map="世界地圖，標出每一章去過的地方", cover="放大封面")
    assert len(D.TRAVEL) == len(NOVEL) and D.PARTS[-1][1] >= len(NOVEL)
    tabs = "" if len(parts) < 2 else '<div class="parts">' + "".join(
        f'<a href="#part{i}" data-part="{i}">' + (f'<img src="{up}assets/img/cover/{k}-s.webp" alt="" width="480" height="702" loading="lazy">' if has_cover(k) else "")
        + f'<span class="no">{n}</span><strong>{e(title)}</strong><span class="meta">{rng}</span></a>'
        for i, (a, b, n, title, k, d, rng) in enumerate(parts, 1)) + "</div>"
    lists = ""
    for i, (a, b, n, title, k, d, rng) in enumerate(parts, 1):
        rows = ""
        for c in range(a, b + 1):
            x, (mine, other) = stops[c - 1], D.TRAVEL[c - 1]
            assert all(p in D.SPOTS for p in mine + other)
            rows += (f'<details data-ch="{c}" data-main="{" ".join(mine)}" data-side="{" ".join(other)}"><summary><span class="no">{x["no"]}</span><strong>{e(x["title"])}</strong></summary>'
                     f'<div><p class="meta">{e(x["when"])}<br>{e(x["where"])}</p><p>{e(x["blurb"])}</p><a class="btn" href="{x["href"]}">{t["read"]}</a></div></details>')
        head = f'<h3><span>{n}</span>{e(title)}</h3><p>{e(d)}</p>' if len(parts) > 1 else ""
        lists += f'<section id="part{i}" class="part">{head}{rows}</section>'
    # 去過的地方：依緯度由上往下畫，南邊的標籤才不會被蓋住
    used = {p for m, o in D.TRAVEL[:n_ch] for p in m + o}
    pins = "".join(f'<g class="pin" data-spot="{k}" data-x="{x}" data-y="{y}" transform="translate({x} {y})"><circle class="hit" r="16"/><circle class="halo" r="13"/><circle class="dot" r="5"/>'
                   f'<text>{e(spots[k])}</text></g>' for k, (_, x, y) in sorted(D.SPOTS.items(), key=lambda q: q[1][2]) if k in used)
    m = f"{up}assets/img/map.svg"
    return f"""<div class="atlas">{tabs}
<div class="atlas-in">
<div class="chart"><svg viewBox="380 62 540 380" role="img" aria-label="{t["map"]}"><use class="land" href="{m}#land"/><use class="border" href="{m}#border"/><use class="near" href="{m}#near"/><use class="lake" href="{m}#lake"/><g class="ways"></g><g class="pins">{pins}</g></svg>
<button type="button" class="world" hidden>{t["world"]}</button>
<p class="legend"><span class="k1"></span>{t["mine"]}<span class="k2"></span>{t["other"]}</p></div>
<div class="lists">{lists}</div>
</div></div>"""


# ── 首頁 ─────────────────────────────────────────────
def home():
    a, b, arc, _ = D.ARC
    two1 = '<h3 class="set">入學篇　第 1 到 10 章</h3>' if D.SONGS2 else ""
    two2 = f'<h3 class="set">{arc}　第 {a} 到 {b} 章</h3><div class="two">' + "".join(
        f'<figure><img src="assets/img/scene/{k}-s.webp" alt="{e(alt)}" loading="lazy"><figcaption><strong lang="ja">{ja}</strong><span>{kind}，{ln}</span><audio controls preload="none" src="assets/media/{k}.mp3"></audio></figcaption></figure>'
        for k, ja, zh, kind, info, ln, alt in D.SONGS2) + "</div>" if D.SONGS2 else ""
    leads = "".join(
        f'<a class="lead" href="characters.html#{p["id"]}"><img src="assets/img/cast/{p["id"]}.webp" alt="" loading="lazy">'
        f'<strong>{p["name"]}</strong><span>{e(p["role"])}</span></a>' for p in D.LEADS)
    total = sum(len(p) for c in NOVEL for s in c["sections"] for p in s["p"])
    body = f"""
<section class="hero">
<video autoplay muted loop playsinline poster="assets/img/scene/z1.webp" aria-hidden="true"><source src="assets/media/hero.mp4" type="video/mp4"></video>
<div class="hero-in">
<h1>時序紀行<span lang="en">CHRONICLE ZERO</span></h1>
<p>從落榜的夏天，到敲響窗戶的冬夜</p>
<div class="acts"><a class="btn solid" id="start" href="read/ch01.html">從第一章開始讀</a><a class="btn" href="#pv">看 PV</a></div>
</div>
</section>

<section class="dark pv" id="pv">
<div class="wrap">
<video controls preload="none" playsinline poster="assets/img/scene/c2.webp"><source src="assets/media/pv.mp4" type="video/mp4"></video>
<p class="under">PV，1 分 22 秒。日文配音，繁體中文字幕。<a href="media.html#anime">京都篇 PV 與 OP、ED 動畫</a></p>
</div>
</section>

<section class="wrap intro">
<h2>他沒有考上任何一所大學，<br>卻被一所地圖上找不到的學院錄取了。</h2>
<div>
<p>二〇二七年八月，十八歲的林予辰落榜。同一天，他收到柏林「阿斯特拉國際時序學院」的入學信。那裡的學生來自世界各地，能與歷史、神話和傳說留下的「殘響」締結契約，去觀測並修復出錯的時間。</p>
<p>他沒有家族背景，沒有魔力紀錄，連學院的掃除構裝體都打不過。教務長推薦他的理由只有一個：他知道自己不知道什麼。</p>
</div>
</section>

<section class="wrap" id="route">
<div class="head"><h2>{cn(len(NOVEL))}章，與他們去過的地方</h2>
<p>目前連載到{NOVEL[-1]["no"]}，約 {total // 10000} 萬字，全文都可以在這裡讀。每十章一部，點一章，地圖會帶你到那裡。</p></div>
{atlas()}
</section>

<section class="dark cast-strip">
<div class="wrap"><div class="head"><h2>他們</h2><a href="characters.html">看全部角色</a></div>
<div class="leads">{leads}</div></div>
</section>

<section class="wrap songs-teaser">
<div class="head"><h2>主題曲</h2><a href="media.html#op">歌詞與影片</a></div>
{two1}<div class="two">
<figure><img src="assets/img/scene/op-s.webp" alt="予辰與艾莉絲站在金色時鐘前" loading="lazy"><figcaption><strong lang="ja">まだ見ぬ明日へ</strong><span>片頭曲，4 分 05 秒</span><audio controls preload="none" src="assets/media/op.mp3"></audio></figcaption></figure>
<figure><img src="assets/img/scene/ed-s.webp" alt="予辰與艾莉絲在夕陽的窗邊對坐" loading="lazy"><figcaption><strong lang="ja">十二時半の約束</strong><span>片尾曲，4 分鐘</span><audio controls preload="none" src="assets/media/ed.mp3"></audio></figcaption></figure>
</div>{two2}
</section>
"""
    page("index.html", "時序紀行 CHRONICLE ZERO", "落榜的那天，他被一所地圖上找不到的學院錄取了。長篇奇幻小說《時序紀行》全文、PV、角色與主題曲。",
         body, "home", cls="home")


# ── 閱讀頁 ────────────────────────────────────────────
PRE = "<script>try{var s=JSON.parse(localStorage.getItem('cz-read')||'{}');document.documentElement.dataset.size=s.size||2;if(s.theme)document.documentElement.dataset.theme=s.theme}catch(_){}</script>\n"


def para_class(t):
    if re.fullmatch(r"[\s＊*※・…—-]+", t):
        return "brk"
    return "note" if t.startswith("——") else "echo" if t.startswith("『") else ""


def para(t):
    cls = para_class(t)
    return f'<p class="{cls}">{e(t)}</p>' if cls else f"<p>{e(t)}</p>"


def illust(k, alt, up="../", label="放大插圖"):
    return (f'<figure class="illust" id="{k}"><a href="{up}assets/img/scene/{k}.webp" data-sheet aria-label="{label}">'
            f'<img src="{up}assets/img/scene/{k}.webp" alt="{e(alt)}" loading="lazy" width="1216" height="704"></a></figure>')


def reader():
    n_all = len(NOVEL)
    for i, (n, c) in enumerate(zip(NOVEL, D.CHAPTERS), 1):
        words = sum(len(p) for s in n["sections"] for p in s["p"])
        toc, secs = "", ""
        # 每張插圖只放在第一個符合的段落後面；圖檔還沒有就先不放
        left = [x for x in D.ILLUST if x[0] == i and (ROOT / f"assets/img/scene/{x[2]}.webp").exists()]

        def pop(p):
            hit = [x for x in left if p.startswith(x[1])]
            for x in hit:
                left.remove(x)
            return [(k, alt) for _, _, k, alt in hit]

        for j, s in enumerate(n["sections"], 1):
            num, title = re.match(r"(\d+)\s*(.*)", s["title"]).groups()
            toc += f'<li><a href="#s{j}">{e(title)}</a></li>'
            ps = "".join(para(p) + "".join(illust(k, alt) for k, alt in pop(p)) for p in s["p"])
            secs += f'<section id="s{j}"><h2><span>{int(num)}</span>{e(title)}</h2>{ps}</section>\n'
        assert not left, f"第{i}章的插圖找不到段落：{left}"
        epi = "".join(f"<blockquote>{e(q.strip('「」'))}</blockquote>" for q in n["epigraph"])
        fig = f'<img src="../assets/img/scene/{c["img"]}.webp" alt="{e(c["alt"])}">' if c["img"] else ""
        prev = f'<a rel="prev" href="ch{i-1:02d}.html"><span>上一章</span>{e(NOVEL[i-2]["title"])}</a>' if i > 1 else "<span></span>"
        nxt = (f'<a rel="next" href="ch{i+1:02d}.html"><span>下一章</span>{e(NOVEL[i]["title"])}</a>' if i < n_all
               else '<a rel="next" href="../index.html#route"><span>目前連載到這裡</span>回到目錄</a>')
        # 太長的章名在逗號後換行，直排時才不會剩一個字落單
        lines = e(n["title"]).replace("，", "，<br>") if len(n["title"]) > 10 else e(n["title"])
        body = f"""
<div class="cover{'' if fig else ' plain'}">
{fig}
<div class="cover-in">
<h1><span class="no">{next(f"{p[2]}　" for p in D.PARTS if p[0] <= i <= p[1])}{n["no"]}</span>{lines}</h1>
<div class="cover-side">{epi}<p class="meta">{e(c["when"])}<br>{e(c["where"])}<br>約 {round(words, -3) // 1000 / 10:g} 萬字</p></div>
</div>
</div>
<div class="bar" id="bar">
<details class="toc"><summary>{n["no"]}　<span id="here">{len(n["sections"])} 節</span></summary><ol>{toc}</ol></details>
<div class="tools">
<button type="button" data-size="-1" aria-label="縮小字級">字－</button><button type="button" data-size="1" aria-label="放大字級">字＋</button>
<button type="button" id="theme" aria-pressed="false">夜間</button>
</div>
<i id="prog"></i>
</div>
<article class="text" data-ch="{i}" data-title="{e(n["no"] + " " + n["title"])}">
{secs}</article>
<nav class="pn" aria-label="章節切換">{prev}{nxt}</nav>
<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>
"""
        part = next(p for p in D.PARTS if p[0] <= i <= p[1])
        if i == part[0] and has_cover(part[4]):
            body = (f'<div class="part-open"><a href="../assets/img/cover/{part[4]}.webp" data-sheet aria-label="放大封面"><img src="../assets/img/cover/{part[4]}.webp" alt="{part[2]} {part[3]}封面" width="1000" height="1462"></a>'
                    f'<p><span>{part[2]}</span><strong>{part[3]}</strong>{e(part[5])}</p></div>') + body
        style = ";".join(f"--{k.replace('_', '-')}:{c[k]}" for k in ("paper", "ink", "accent", "cover", "cover_ink"))
        page(f"read/ch{i:02d}.html", f'{n["no"]}　{n["title"]}｜時序紀行', c["blurb"], body, "story", 1,
             "read" + (" night-paper" if i == 7 else ""), style, PRE)


# ── 角色 ─────────────────────────────────────────────
def person(p, lead=False):
    facts = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in
                    (("身分", p["role"]), ("出身", p.get("home")), ("契約殘響", p.get("echo")), ("登場", p.get("since"))) if v)
    latin = f'<span lang="en">{p["latin"]}</span>' if p.get("latin") else ""
    quote = ""
    if p.get("quote"):
        ch, q = p["quote"]
        note = f'<small>{e(p["note"])}</small>' if p.get("note") else ""
        quote = f'<blockquote>「{e(q)}」{note}<cite><a href="read/ch{ch:02d}.html">{NOVEL[ch-1]["no"]}</a></cite></blockquote>'
    pic = ""
    if (ROOT / f'assets/img/cast/{p["id"]}.webp').exists():
        pic = (f'<a class="pic" href="assets/img/sheet/{p["id"]}.webp" data-sheet aria-label="放大{p["name"]}的立繪">'
               f'<img src="assets/img/cast/{p["id"]}.webp" alt="{p["name"]}" loading="lazy" width="600" height="750"></a>\n')
    return f"""<article class="person{' is-lead' if lead else ''}" id="{p["id"]}">
{pic}<div class="bio"><h3>{p["name"]}{latin}</h3>
<p>{e(p["text"])}</p>
{quote}
<dl>{facts}</dl></div></article>"""


def cast_tabs():
    """[(分類 id, 中文, 英文, [(小組 id, 中文, 英文, 說明, 人物)])]，每個人剛好出現一次"""
    old = {g[0]: g for g in D.GROUPS}
    everyone = {p["id"]: p for p in D.LEADS + [p for g in D.GROUPS for p in g[3]]}
    for when, items in D.LATER:
        everyone.update({p["id"]: dict(p, since=when.replace("登場", "")) for p in items})
    out, used = [], []
    for tid, zh, en, groups in D.CAST_TABS:
        gs = []
        for gid, name, gen, more in groups:
            people = D.LEADS if gid == "leads" else old[gid][3] if gid in old else []
            people = [everyone[p["id"]] for p in people] + [everyone[i] for i in more.split()]
            used += [p["id"] for p in people]
            gs.append((gid, name or old[gid][1], gen, old[gid][2] if gid in old else "", people))
        out.append((tid, zh, en, gs))
    assert sorted(used) == sorted(everyone), set(everyone) ^ set(used) or "重複的人物"
    return out


def tabs(items, label):
    """items: [(id, 標題, 小字, 內容)]。沒有 JavaScript 時全部內容照順序顯示"""
    nav = "".join(f'<a href="#{i}"><strong>{t}</strong><span>{n}</span></a>' for i, t, n, _ in items)
    out = f'<nav class="wrap tabs" id="tabs" aria-label="{label}">{nav}</nav>'
    for k, (i, t, _, html) in enumerate(items):
        nxt = f'<p class="wrap next-tab"><a href="#{items[k+1][0]}">{items[k+1][1]} →</a></p>' if k + 1 < len(items) else ""
        out += f'<div class="panel" id="{i}">{html}{nxt}</div>'
    return out


def characters():
    items, total = [], 0
    for tid, name, _, groups in cast_tabs():
        html, n = "", sum(len(g[4]) for g in groups)
        if len(groups) > 1 and tid != "main":
            html += '<nav class="wrap jump" aria-label="小組">' + "".join(f'<a href="#{g[0]}">{g[1]}</a>' for g in groups) + "</nav>"
        for gid, title, _, desc, people in groups:
            if gid == "leads":
                html += '<section class="wrap" id="leads" aria-label="主要角色"><div class="lead-list">' + "".join(person(p, True) for p in people) + "</div></section>"
            else:
                html += (f'<section class="wrap group" id="{gid}"><div class="head"><h2>{title}</h2>{f"<p>{e(desc)}</p>" if desc else ""}</div>'
                         f'<div class="people">{"".join(person(p) for p in people)}</div></section>')
        total += n
        items.append((tid, name, f"{n} 人", html))
    out = (f'<div class="wrap page-head"><h1>角色</h1><p>到{NOVEL[-1]["no"]}為止登場的 {total} 個人。選一個分類來看，點圖片可以放大立繪。介紹會提到劇情，後來才登場的人都標了是第幾章。</p></div>'
           + tabs(items, "角色分類") + '<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>')
    page("characters.html", "角色｜時序紀行", "林予辰、艾莉絲、九條紫蘭，以及第七桌、學生會與教授們。", out, "cast")


# ── 世界 ─────────────────────────────────────────────
def world():
    rules = "".join(f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div>" for a, b in D.RULES)
    steps = "".join(f"<li><h3>{a}</h3><p>{e(b)}</p></li>" for a, b in D.STEPS)
    depts = "".join(f'<tr><th scope="row"><i style="background:{c}"></i>{n}</th><td>{cn}</td><td>{e(d)}</td><td>{e(h)}</td></tr>' for n, cn, c, d, h in D.DEPTS)
    echoes = ""
    for p in D.LEADS + [p for g in D.GROUPS for p in g[3]]:
        if p.get("echo"):
            a, b = p["echo"].split("：", 1)
            echoes += f'<tr><th scope="row"><a href="characters.html#{p["id"]}">{p["name"]}</a></th><td>{e(a)}</td><td>{e(b)}</td></tr>'
    places = "".join(
        f'<figure><a href="assets/img/scene/{k}.webp" data-sheet aria-label="放大{n}"><img src="assets/img/scene/{k}-s.webp" alt="{n}" loading="lazy" width="720" height="411"></a>'
        f'<figcaption><strong>{n}</strong><span>{w}</span>{e(t)}</figcaption></figure>' for k, n, w, t in D.PLACES)
    body = f"""
<div class="world-hero"><img src="assets/img/scene/c2.webp" alt="晨霧中的阿斯特拉國際時序學院"><div class="wrap"><h1>阿斯特拉國際時序學院</h1><p lang="en">Astra International Academy of Chronology</p></div></div>
<section class="wrap split"><h2>一所負責照顧時間的學校</h2><div class="prose">
<p>學院藏在柏林格魯內瓦爾德森林深處，起源已經沒有人說得清楚。它不是一般的魔法學校。這裡的工作是觀測、研究、保護歷史，並且在歷史出錯的時候修復它。</p>
<p>校徽是一本展開的書，和一座沒有指針的時鐘：知識、歷史，以及還沒有被決定的未來。</p></div></section>
<section class="wrap"><h2>五條不能退讓的原則</h2><div class="rules">{rules}</div></section>
<section class="dark"><div class="wrap"><div class="head"><h2>契約</h2><p>歷史人物、神話、傳說和妖怪，會在時序裡留下「殘響」。與殘響締約的人稱為契約者。締約有四個步驟，缺一不可。</p></div>
<ol class="steps">{steps}</ol></div></section>
<section class="wrap"><div class="head"><h2>每一種能力都有做不到的事</h2><p>已經締約的同學與老師，不含後來的情節。</p></div>
<div class="scroll"><table><thead><tr><th scope="col">契約者</th><th scope="col">殘響與能力</th><th scope="col">能做到什麼，做不到什麼</th></tr></thead><tbody>{echoes}</tbody></table></div></section>
<section class="wrap"><div class="head"><h2>六個學科</h2><p>制服都是近黑的墨藍長袍，用袖口和內襟的細線分辨學科。</p></div>
<div class="scroll"><table class="depts"><thead><tr><th scope="col">學科</th><th scope="col">科線</th><th scope="col">研究什麼</th><th scope="col">主任</th></tr></thead><tbody>{depts}</tbody></table></div></section>
<section class="wrap split"><h2>兩件白色禮袍</h2><div class="prose"><p>學生會長與風紀委員長穿的是象牙白。會長的時序刻紋是金色，右肩披著短披肩，別著家族的白鷹。風紀委員長的刻紋是銀色，左臂有黑底銀紋的臂章，側襬可以固定，方便執勤。</p>
<p>兩件禮袍地位並列。至於一般學生，能力再亮眼也不會自動換裝，特授術裝必須通過審查，而且不會帶來額外的權力。</p></div></section>
<section class="wrap" id="places"><div class="head"><h2>他們去過的地方</h2><p>照故事的順序。點圖片可以放大。</p></div><div class="places">{places}</div></section>
<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>
"""
    page("world.html", "世界｜時序紀行", "阿斯特拉國際時序學院、契約與殘響、六個學科。", body, "world")


# ── 插圖 ─────────────────────────────────────────────
def gallery():
    items, total = [], 0
    for a, b, no, title, _, _ in D.PARTS:
        html, jump, count = "", "", 0
        for i, n in enumerate(NOVEL[a - 1:b], a):
            pics = [x for x in D.ILLUST if x[0] == i and (ROOT / f"assets/img/scene/{x[2]}.webp").exists()]
            # 依內文出現的順序排
            ps = [p for s in n["sections"] for p in s["p"]]
            pics.sort(key=lambda x: next(j for j, p in enumerate(ps) if p.startswith(x[1])))
            if not pics:
                continue
            count += len(pics)
            jump += f'<a href="#ch{i}">{n["no"]}</a>'
            figs = "".join(gallery_item(k, alt, f"read/ch{i:02d}.html#{k}", "看這一段") for _, _, k, alt in pics)
            html += (f'<section class="wrap group" id="ch{i}"><div class="head"><h2><span class="no">{n["no"]}</span>{e(n["title"])}</h2></div>'
                     f'<div class="places arts">{figs}</div></section>')
        if html:
            total += count
            items.append((f"part{len(items) + 1}", f"{no}　{title}", f"{count} 張", f'<nav class="wrap jump" aria-label="{no}的章節">{jump}</nav>{html}'))
    cov = [(k, f"{n}　{t}", a) for a, _, n, t, k, _ in D.PARTS if has_cover(k)]
    if has_cover(D.ARC[3]):
        cov.insert(2, (D.ARC[3], f"{D.ARC[2]}　第{cn(D.ARC[0])}到{cn(D.ARC[1])}章", D.ARC[0]))
    if cov:
        items.append(("covers", "封面", f"{len(cov)} 張", '<section class="wrap group" aria-label="封面"><div class="covers">' + "".join(
            f'<figure><a href="assets/img/cover/{k}.webp" data-sheet aria-label="放大封面"><img src="assets/img/cover/{k}-s.webp" alt="{t}封面" loading="lazy" width="480" height="702"></a>'
            f'<figcaption><a href="read/ch{a:02d}.html">{t}</a></figcaption></figure>' for k, t, a in cov) + "</div></section>"))
    if D.SPECIAL:
        items.append(("special", "特別插圖", f"{len(D.SPECIAL)} 張", '<section class="wrap group" aria-label="特別插圖"><div class="places arts">' + "".join(
            f'<figure><a href="assets/img/scene/{k}.webp" data-sheet aria-label="放大插圖"><img src="assets/img/scene/{k}-s.webp" alt="{e(alt)}" loading="lazy" width="720" height="405"></a>'
            f'<figcaption><strong>{e(t)}</strong>{e(alt)}</figcaption></figure>' for k, t, alt in D.SPECIAL) + "</div></section>"))
    head = f'<div class="wrap page-head"><h1>插圖</h1><p>小說裡的 {total} 張插圖，分成五部來看。點圖片可以放大，還沒讀到的章節可能會有劇情。</p></div>'
    page("gallery.html", "插圖｜時序紀行", "《時序紀行》全部小說插圖，照五部分類。",
         head + tabs(items, "插圖分類") + '<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>', "gallery")


def gallery_item(k, alt, link, label, up="", zoom="放大插圖"):
    return (f'<figure><a href="{up}assets/img/scene/{k}.webp" data-sheet aria-label="{zoom}"><img src="{up}assets/img/scene/{k}-s.webp" alt="{e(alt)}" '
            f'loading="lazy" width="720" height="417"></a><figcaption>{e(alt)}<a href="{link}">{label}</a></figcaption></figure>')


# ── 影音 ─────────────────────────────────────────────
def lyrics():
    songs, cur = [], None
    for line in (ROOT / "content/lyrics.md").read_text("utf-8").splitlines():
        line = line.strip()
        if line.startswith("## "):
            cur = []
            songs.append(cur)
        elif cur is None or not line:
            continue
        elif line.startswith("**"):
            cur.append([re.sub(r"\*\*|（.*?）", "", line), []])
        elif "｜" in line and cur:
            ja, zh = (x.strip() for x in line.split("｜", 1))
            cur[-1][1].append((ja, zh))
    return songs


def song_head(t, sub, cover, alt, pre=""):
    """一組主題曲的開頭：對應的封面、名稱、章節範圍"""
    img = (f'<a href="{pre}assets/img/cover/{cover}.webp" data-sheet><img src="{pre}assets/img/cover/{cover}-s.webp" width="480" height="702" alt="{e(alt)}" loading="lazy"></a>'
           if has_cover(cover) else "")
    return f'<section class="wrap song-head">{img}<div><h2>{t}</h2><p>{sub}</p></div></section>'


def media():
    ly = ["".join(f"<h4>{e(h)}</h4>" + "".join(f'<p><span lang="ja">{e(a)}</span>{e(b)}</p>' for a, b in ls)
                      for h, ls in s) for s in lyrics()]
    stills = "".join(f'<a href="assets/img/scene/{k}.webp" data-sheet><img src="assets/img/scene/{k}-s.webp" alt="{e(t)}" loading="lazy"><span>{e(t)}</span></a>' for k, t in D.STILLS)
    vid = lambda src, poster: f'<video controls preload="none" playsinline poster="assets/img/scene/{poster}.webp"><source src="assets/media/{src}.mp4" type="video/mp4"></video>'
    song = lambda i, ja, zh, info, src, ly: f"""<section class="wrap song" id="{i}"><div>{vid(src, src)}
<h2 lang="ja">{ja}</h2><p>{zh}。{info}</p><audio controls preload="none" src="assets/media/{src}.mp3"></audio>
<p><a href="assets/media/{src}.mp3" download>下載 MP3</a></p></div><details class="lyrics" open><summary>歌詞</summary>{ly}</details></section>"""
    a, b, arc, _ = D.ARC
    kyoto = song_head(f"第二組主題曲　{arc}", f"第 {a} 到 {b} 章", D.ARC[3], "京都篇封面") + "".join(
        song(k, ja, f"{kind}〈{zh}〉", info, k, x) for (k, ja, zh, kind, info, _, _), x in zip(D.SONGS2, ly[2:])) if D.SONGS2 else ""
    body = f"""
<section class="dark media-top"><div class="wrap"><h1>影音</h1>
<div class="pvs anime" id="anime"><figure>{vid("pv", "b4")}<figcaption><strong>入學篇 PV</strong>1 分 22 秒，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-kyoto-2", "an-pv-kyoto")}<figcaption><strong>京都篇 PV</strong>1 分 39 秒，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("op-anime", "an-op")}<figcaption><strong>入學篇 OP〈まだ見ぬ明日へ〉</strong>1 分 30 秒，日文歌詞、繁中翻譯</figcaption></figure>
<figure>{vid("ed-anime", "an-ed")}<figcaption><strong>入學篇 ED〈十二時半の約束〉</strong>1 分 30 秒，日文歌詞、繁中翻譯</figcaption></figure>
<figure>{vid("op2-anime", "an-op2")}<figcaption><strong>京都篇 OP〈その名を呼べ〉</strong>1 分 30 秒，日文歌詞、繁中翻譯</figcaption></figure>
<figure>{vid("ed2-anime", "an-ed2")}<figcaption><strong>京都篇 ED〈おかえりを言わせて〉</strong>1 分 30 秒，日文歌詞、繁中翻譯</figcaption></figure></div>
<h2 class="vn-head">視覺小說形式 PV</h2>
<div class="pvs vn"><figure>{vid("pv-vn-table7", "t7-key")}<figcaption><strong>第七桌 PV</strong>1 分 55 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-kyoto-2", "i79")}<figcaption><strong>京都篇 PV</strong>2 分 5 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-delorme", "d-key")}<figcaption><strong>角色 PV：馬提亞斯・德洛姆</strong>1 分 48 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-shiran", "s-key")}<figcaption><strong>角色 PV：九條紫蘭</strong>2 分 2 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-kongming", "k-key")}<figcaption><strong>角色 PV：諸葛孔明</strong>1 分 43 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-oliver", "o-key")}<figcaption><strong>角色 PV：奧利佛・班奈特</strong>2 分 18 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-vn-shiraume", "b-key")}<figcaption><strong>角色 PV：九條白梅</strong>2 分 20 秒，視覺小說形式，日文配音、繁中字幕</figcaption></figure></div></div></section>
{song_head("第一組主題曲　入學篇", "第 1 到 10 章", "cover1", "入學篇封面")}
{song("op", "まだ見ぬ明日へ", "片頭曲〈致尚未見過的明天〉", "予辰的視角。", "op", ly[0])}
{song("ed", "十二時半の約束", "片尾曲〈十二點半的約定〉", "艾莉絲的視角。", "ed", ly[1])}
{kyoto}
<section class="wrap"><div class="head"><h2>PV 場景</h2></div><div class="stills">{stills}</div></section>
<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>
"""
    page("media.html", "影音｜時序紀行", "PV、角色 PV、片頭曲與片尾曲、歌詞與場景。", body, "media", cls="on-dark")


if __name__ == "__main__":
    check_quotes()
    home(); reader(); characters(); world(); gallery(); media()
    build_en.build(sys.modules[__name__])
    (OUT / ".nojekyll").touch()
    print("built", len(list(OUT.rglob("*.html"))), "pages")
