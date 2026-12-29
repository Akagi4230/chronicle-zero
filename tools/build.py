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
import build_comic  # noqa: E402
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
           ("world.html", "世界", "world"), ("comic.html", "漫畫", "comic"), ("gallery.html", "插圖", "gallery"), ("media.html", "影音", "media")]
    links = "".join(f'<a href="{up}{h}"{CUR if k == active else ""}>{t}</a>' for h, t, k in nav)
    if lang == "en":  # 漫畫只有中文
        links = "".join(f'<a href="{up[3:]}{h}"{CUR if k == active else ""}>{EN_NAV[k]}</a>' for h, t, k in nav if k in EN_NAV)
    # 另一個語言的同一頁；還沒翻譯的章節連到英文版的目錄
    m = re.search(r"read/ch(\d+)", path)
    other = path[3:] if lang == "en" else "en/index.html#route" if m and int(m[1]) > build_en.N_EN else "en/index.html" if path.startswith("comic") else f"en/{path}"
    switch = (f'<a class="lang" href="{up}{other}" lang="zh-Hant" hreflang="zh-Hant">中文</a>' if lang == "en"
              else f'<a class="lang" href="{up}{other}" lang="en" hreflang="en" aria-label="English version">EN</a>')
    clean = lambda x: D.SITE + re.sub(r"index\.html$", "", x)
    url = clean(path)
    alt = "" if "#" in other or path.startswith("comic") else (f'<link rel="alternate" hreflang="{lang}" href="{url}">\n'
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


# ── 路線圖 ────────────────────────────────────────────
LANES = ["台北 1996", "台北", "柏林", "德勒斯登", "大阪", "京都", "彥根", "東京"]
# 每章的停靠點：(章內位置 -0.5~0.5, 路線)
MAIN = [(1, -.3, 1), (1, .2, 2), (2, 0, 2), (3, 0, 2), (4, 0, 2), (5, 0, 2), (6, -.25, 2), (6, .25, 0),
        (7, 0, 0), (8, -.25, 2), (8, .1, 2), (9, 0, 2), (10, -.36, 2), (10, 0, 3), (10, .36, 5),
        (11, 0, 5), (12, 0, 5), (13, 0, 5), (14, 0, 5), (15, 0, 5),
        (16, 0, 5), (17, 0, 5), (18, 0, 5),
        (19, 0, 5), (20, 0, 5), (21, 0, 5), (22, 0, 5), (23, 0, 5), (24, 0, 5), (25, 0, 5)]
PAST = ' class="past"'
SIDE = [[(9, -.25, 4), (9, .25, 5)], [(15, -.25, 5), (15, .25, 6)], [(17, -.3, 7), (18, -.3, 7), (18, .05, 6), (18, .3, 5)], [(19, -.3, 2), (19, .3, 5)]]


def curve(points, vertical):
    d = ""
    for i, (x, y) in enumerate(points):
        if i == 0:
            d = f"M{x:g} {y:g}"
            continue
        px, py = points[i - 1]
        if vertical:
            m = (py + y) / 2
            d += f"C{px:g} {m:g} {x:g} {m:g} {x:g} {y:g}"
        else:
            m = (px + x) / 2
            d += f"C{m:g} {py:g} {m:g} {y:g} {x:g} {y:g}"
    return d


def route(lanes_=LANES, stops=None):
    """stops 可以只給前幾章，路線圖就只畫到那裡。"""
    # 桌機：橫向，每章一欄，對齊下方的章名
    n_ch = len(stops) if stops else len(NOVEL)
    MAIN_ = [x for x in MAIN if x[0] <= n_ch]
    SIDE_ = [g for g in SIDE if g[-1][0] <= n_ch]
    X = lambda c, o: 120 + (c - .5 + o) * 1000 / n_ch
    Y = lambda l: 28 + l * 46
    m = [(X(c, o), Y(l)) for c, o, l in MAIN_]
    s = [[(X(c, o), Y(l)) for c, o, l in g] for g in SIDE_]
    lanes = "".join(
        f'<line x1="120" x2="1120" y1="{Y(i)}" y2="{Y(i)}"{PAST if i == 0 else ""}/>'
        f'<text x="0" y="{Y(i) + 5}">{n}</text>' for i, n in enumerate(lanes_))
    dots = lambda pts, r: "".join(f'<circle cx="{x:g}" cy="{y:g}" r="{r}"/>' for x, y in pts)
    svg = (f'<svg class="map" viewBox="0 0 1120 378" aria-hidden="true"><g class="lanes">{lanes}</g>'
           f'<g class="side">{"".join(f'<path d="{curve(g, False)}"/>{dots(g, 5)}' for g in s)}</g>'
           f'<g class="main"><path d="{curve(m, False)}"/>{dots(m, 6.5)}</g></svg>')
    # 手機：直向，每章一列
    VX = lambda l: 8 + l * 12.5
    VY = lambda c, o: (c - .5 + o) * 100
    vm = [(VX(l), VY(c, o)) for c, o, l in MAIN_]
    vs = [[(VX(l), VY(c, o)) for c, o, l in g] for g in SIDE_]
    vsvg = (f'<svg class="vmap" viewBox="0 0 104 {n_ch * 100}" preserveAspectRatio="none" aria-hidden="true"><g class="lanes">'
            + "".join(f'<line x1="{VX(i)}" x2="{VX(i)}" y1="0" y2="{n_ch * 100}"{PAST if i == 0 else ""}/>' for i in range(len(LANES)))
            + f'</g><g class="side">{"".join(f'<path d="{curve(g, True)}"/>{dots(g, 4)}' for g in vs)}</g>'
              f'<g class="main"><path d="{curve(vm, True)}"/>{dots(vm, 5)}</g></svg>')
    stops = stops or [dict(href=f"read/ch{i:02d}.html", no=n["no"], title=n["title"], when=c["when"], where=c["where"], blurb=c["blurb"])
                      for i, (n, c) in enumerate(zip(NOVEL, D.CHAPTERS), 1)]
    items = "".join(
        f'<li><a href="{x["href"]}" data-blurb="{e(x["blurb"])}" data-when="{e(x["when"])}" data-where="{e(x["where"])}">'
        f'<span class="no">{x["no"]}</span><strong>{e(x["title"])}</strong>'
        f'<span class="meta">{e(x["when"])}<br>{e(x["where"])}</span></a></li>' for x in stops)
    f = stops[0]
    return (f'<div class="route{" many" if n_ch > 12 else ""}" style="--n:{n_ch}">{svg}<div class="stops">{vsvg}<ol>{items}</ol></div>'
            f'<div class="caption" id="caption" aria-hidden="true"><p class="meta">{e(f["when"])}　{e(f["where"])}</p><p>{e(f["blurb"])}</p></div></div>')


# ── 首頁 ─────────────────────────────────────────────
def home():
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
<p class="under">PV，1 分 22 秒。日文配音，繁體中文字幕。</p>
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
<div class="head"><h2>二十五章，與他們去過的地方</h2>
<p>目前連載到{NOVEL[-1]["no"]}，約 {total // 10000} 萬字，全文都可以在這裡讀。</p></div>
{route()}
<p class="legend"><span class="k1"></span>予辰的行程<span class="k2"></span>同一時間的其他地方</p>
</section>

<section class="dark cast-strip">
<div class="wrap"><div class="head"><h2>他們</h2><a href="characters.html">看全部角色</a></div>
<div class="leads">{leads}</div></div>
</section>

<section class="wrap songs-teaser">
<div class="head"><h2>主題曲</h2><a href="media.html#op">歌詞與影片</a></div>
<div class="two">
<figure><img src="assets/img/scene/op-s.webp" alt="予辰與艾莉絲站在金色時鐘前" loading="lazy"><figcaption><strong lang="ja">まだ見ぬ明日へ</strong><span>片頭曲，4 分 05 秒</span><audio controls preload="none" src="assets/media/op.mp3"></audio></figcaption></figure>
<figure><img src="assets/img/scene/ed-s.webp" alt="予辰與艾莉絲在夕陽的窗邊對坐" loading="lazy"><figcaption><strong lang="ja">十二時半の約束</strong><span>片尾曲，4 分鐘</span><audio controls preload="none" src="assets/media/ed.mp3"></audio></figcaption></figure>
</div>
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
<h1><span class="no">{n["no"]}</span>{lines}</h1>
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
        style = ";".join(f"--{k.replace('_', '-')}:{c[k]}" for k in ("paper", "ink", "accent", "cover", "cover_ink"))
        page(f"read/ch{i:02d}.html", f'{n["no"]}　{n["title"]}｜時序紀行', c["blurb"], body, "story", 1,
             "read" + (" night-paper" if i == 7 else ""), style, PRE)


# ── 角色 ─────────────────────────────────────────────
def person(p, lead=False):
    facts = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in
                    (("身分", p["role"]), ("出身", p.get("home")), ("契約殘響", p.get("echo"))) if v)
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


def characters():
    total = len(D.LEADS) + sum(len(g[3]) for g in D.GROUPS) + sum(len(g[1]) for g in D.LATER)
    jump = "".join(f'<a href="#{gid}">{name}</a>' for gid, name, _, _ in D.GROUPS)
    jump += "".join(f'<a href="#later{i}">{when}</a>' for i, (when, _) in enumerate(D.LATER, 1))
    out = (f'<div class="wrap page-head"><h1>角色</h1><p>到{NOVEL[-1]["no"]}為止登場的 {total} 個人。點圖片可以看完整立繪，每一句台詞都出自小說。</p>'
           f'<nav class="jump" aria-label="角色分類"><a href="#leads">主要角色</a>{jump}</nav></div>')
    out += '<section class="wrap" id="leads" aria-label="主要角色"><div class="lead-list">' + "".join(person(p, True) for p in D.LEADS) + "</div></section>"
    for gid, name, desc, people in D.GROUPS:
        out += (f'<section class="wrap group" id="{gid}"><div class="head"><h2>{name}</h2><p>{e(desc)}</p></div>'
                f'<div class="people">{"".join(person(p) for p in people)}</div></section>')
    later = ""
    for i, (when, items) in enumerate(D.LATER, 1):
        later += f"<details open id='later{i}'><summary>{when}</summary><div class='people'>{''.join(person(p) for p in items)}</div></details>"
    out += f'<section class="wrap group"><div class="head"><h2>後來才登場的人</h2><p>這裡會提到劇情。還沒讀到的話，可以先把那一章收起來。</p></div>{later}</section>'
    out += '<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>'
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
    out, total = "", 0
    for i, n in enumerate(NOVEL, 1):
        pics = [x for x in D.ILLUST if x[0] == i and (ROOT / f"assets/img/scene/{x[2]}.webp").exists()]
        # 依內文出現的順序排
        ps = [p for s in n["sections"] for p in s["p"]]
        pics.sort(key=lambda x: next(j for j, p in enumerate(ps) if p.startswith(x[1])))
        if not pics:
            continue
        total += len(pics)
        figs = "".join(gallery_item(k, alt, f"read/ch{i:02d}.html#{k}", "看這一段") for _, _, k, alt in pics)
        out += (f'<section class="wrap group" id="ch{i}"><div class="head"><h2><span class="no">{n["no"]}</span>{e(n["title"])}</h2></div>'
                f'<div class="places arts">{figs}</div></section>')
    jump = "".join(f'<a href="#ch{i}">{n["no"]}</a>' for i, n in enumerate(NOVEL, 1) if f'id="ch{i}"' in out)
    head = (f'<div class="wrap page-head"><h1>插圖</h1><p>小說裡的 {total} 張插圖，照章節排列。點圖片可以放大，還沒讀到的章節可能會有劇情。</p>'
            f'<nav class="jump" aria-label="章節">{jump}</nav></div>')
    page("gallery.html", "插圖｜時序紀行", "《時序紀行》全部小說插圖，照章節排列。",
         head + out + '<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>', "gallery")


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


def media():
    op, ed = ("".join(f"<h4>{e(h)}</h4>" + "".join(f'<p><span lang="ja">{e(a)}</span>{e(b)}</p>' for a, b in ls)
                      for h, ls in s) for s in lyrics())
    stills = "".join(f'<a href="assets/img/scene/{k}.webp" data-sheet><img src="assets/img/scene/{k}-s.webp" alt="{e(t)}" loading="lazy"><span>{e(t)}</span></a>' for k, t in D.STILLS)
    vid = lambda src, poster: f'<video controls preload="none" playsinline poster="assets/img/scene/{poster}.webp"><source src="assets/media/{src}.mp4" type="video/mp4"></video>'
    song = lambda i, ja, zh, info, src, ly: f"""<section class="wrap song" id="{i}"><div>{vid(src, src)}
<h2 lang="ja">{ja}</h2><p>{zh}。{info}</p><audio controls preload="none" src="assets/media/{src}.mp3"></audio>
<p><a href="assets/media/{src}.mp3" download>下載 MP3</a></p></div><details class="lyrics" open><summary>歌詞</summary>{ly}</details></section>"""
    body = f"""
<section class="dark media-top"><div class="wrap"><h1>影音</h1>
<div class="pvs"><figure>{vid("pv", "b4")}<figcaption><strong>作品 PV</strong>1 分 22 秒，日文配音、繁中字幕</figcaption></figure>
<figure>{vid("pv-delorme", "d-key")}<figcaption><strong>角色 PV：馬提亞斯・德洛姆</strong>46 秒，日文配音、繁中字幕</figcaption></figure></div></div></section>
{song("op", "まだ見ぬ明日へ", "片頭曲〈致尚未見過的明天〉", "予辰的視角。", "op", op)}
{song("ed", "十二時半の約束", "片尾曲〈十二點半的約定〉", "艾莉絲的視角。", "ed", ed)}
<section class="wrap"><div class="head"><h2>PV 場景</h2></div><div class="stills">{stills}</div></section>
<dialog id="sheet"><button type="button" aria-label="關閉">關閉</button><img alt=""></dialog>
"""
    page("media.html", "影音｜時序紀行", "PV、角色 PV、片頭曲與片尾曲、歌詞與場景。", body, "media", cls="on-dark")


if __name__ == "__main__":
    check_quotes()
    home(); reader(); characters(); world(); gallery(); media()
    build_comic.build(sys.modules[__name__])
    build_en.build(sys.modules[__name__])
    (OUT / ".nojekyll").touch()
    print("built", len(list(OUT.rglob("*.html"))), "pages")
