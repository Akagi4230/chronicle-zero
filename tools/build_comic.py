"""漫畫：把 content/comic/chNN.txt 的分鏡排成網頁。

格式（每一格由右往左、由上往下）：
  # 章的說明文字
  === 頁說明                     新的一頁
  --- 4 ~2                       新的一列：高度比例，~ 是下緣傾斜（右高左低為正）
  [圖檔 w=5 at=50,40 z=1.2 s=3 bg=#111]   一格：寬度比例、取景中心 %、放大、左緣傾斜
  說 .3,.2 >.5,.6 | 台詞          對話框中心（格內 0~1）與尾巴指向；/ 是手動換行；中心可以省略，會自動排
類型：說 喊 心 機（電話、廣播、文字訊息） 旁（旁白） 念（沒有框的內心話） 音（音效）
選項：f=36 字級、r=-10 旋轉、c=#fff 字色、n=8 每行最多字數
圖檔開頭是 @ 的用 assets/img/scene/，其他用 assets/img/comic/；- 是沒有圖的底色格
"""
import math
import os
import re
import struct
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content/comic"
W, H, GAP = 1000, 1414, 13
FS = dict(說=31, 喊=38, 心=30, 機=28, 旁=28, 念=33, 音=74)
KINDS = dict(說="say", 喊="yell", 心="think", 機="wire", 旁="nar", 念="mind", 音="sfx")
NO_HEAD = "，。、！？…—」』）：；～・"
NO_TAIL = "「『（"


def webp_size(path):
    b = path.read_bytes()[:40]
    k = b[12:16]
    if k == b"VP8 ":
        w, h = struct.unpack("<HH", b[26:30])
        return w & 0x3fff, h & 0x3fff
    if k == b"VP8L":
        n = struct.unpack("<I", b[21:25])[0]
        return (n & 0x3fff) + 1, (n >> 14 & 0x3fff) + 1
    return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1


# ── 讀分鏡 ───────────────────────────────────────────
def opts(s):
    return dict(re.findall(r"(\w+)=(\S+)", s))


def parse(path):
    pages, intro = [], ""
    for no, line in enumerate(path.read_text("utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith(("圖", "//")):
            continue
        try:
            if line.startswith("# "):
                intro = line[2:]
            elif line.startswith("==="):
                pages.append(dict(alt=line[3:].strip(), rows=[]))
            elif line.startswith("---"):
                m = re.match(r"---\s*([\d.]+)(?:\s*~(-?[\d.]+))?", line)
                pages[-1]["rows"].append(dict(h=float(m[1]), slant=float(m[2] or 0), cells=[]))
            elif line.startswith("["):
                name, rest = re.match(r"\[(\S+)\s*(.*)\]", line).groups()
                o = opts(rest)
                at = [float(x) / 100 for x in o.get("at", "50,50").split(",")]
                pages[-1]["rows"][-1]["cells"].append(dict(
                    img=name, w=float(o.get("w", 1)), at=at, z=float(o.get("z", 1)), slant=float(o.get("s", 0)), bg=o.get("bg"), text=[]))
            else:
                head, text = line.split("|", 1)
                k, x, y, rest = re.match(r"(\S)\s*(?:(-?[\d.]+),(-?[\d.]+))?\s*(.*)", head).groups()
                o = opts(rest)
                tail = re.search(r">(-?[\d.]+),(-?[\d.]+)", rest)
                pages[-1]["rows"][-1]["cells"][-1]["text"].append(dict(
                    k=k, x=x and float(x), y=y and float(y), tail=tuple(map(float, tail.groups())) if tail else None, o=o, t=text.strip()))
        except Exception as x:
            raise SystemExit(f"{path.name}:{no} 看不懂：{line}\n{x!r}")
    return intro, pages


def layout(page):
    """每一格的四個角（右上、左上、左下、右下），單位是頁寬 1000。"""
    rows = page["rows"]
    total = sum(r["h"] for r in rows)
    room = H - GAP * (len(rows) + 1)
    y, prev = GAP, 0
    for i, r in enumerate(rows):
        h = room * r["h"] / total
        sl = 0 if i == len(rows) - 1 else r["slant"] * 10
        # 上下緣在 x 的高度
        top = lambda x, y=y, s=prev: y + s * (0.5 - x / W)
        bot = lambda x, y=y + h, s=sl: y + s * (0.5 - x / W)
        cw = sum(c["w"] for c in r["cells"])
        wide = W - GAP * (len(r["cells"]) + 1)
        x, ps = W - GAP, 0
        for j, c in enumerate(r["cells"]):
            w = wide * c["w"] / cw
            s = 0 if j == len(r["cells"]) - 1 else c["slant"] * 10
            tr, br, tl, bl = x + ps, x - ps, x - w + s, x - w - s
            c["poly"] = [(tr, top(tr)), (tl, top(tl)), (bl, bot(bl)), (br, bot(br))]
            xs, ys = [p[0] for p in c["poly"]], [p[1] for p in c["poly"]]
            c["box"] = (min(xs), min(ys), max(xs), max(ys))
            x, ps = x - w - GAP, s
        y, prev = y + h + GAP, sl


# ── 文字 ─────────────────────────────────────────────
def wrap(t, limit):
    """直排換行：盡量在標點後斷，各行長度接近，標點不放在行首。"""
    if "/" in t:
        return t.split("/")
    n = len(t)
    if n <= limit:
        return [t]
    cols = math.ceil(n / limit)
    ideal = n / cols
    best = {0: (0, [])}
    for i in range(1, n + 1):
        cand = []
        for j in range(max(0, i - limit - 1), i):
            if j not in best or (i < n and (t[i] in NO_HEAD or t[i - 1] in NO_TAIL or re.match(r"[A-Za-z0-9.][A-Za-z0-9.]", t[i-1:i+1]))):
                continue
            size = i - j
            over = 40 if size > limit and t[i - 1] not in NO_HEAD else 0
            cost = (size - ideal) ** 2 + 5 + over - (9 if i < n and t[i - 1] in "，。！？…：；" else 0)
            cand.append((best[j][0] + cost, best[j][1] + [t[j:i]]))
        if cand:
            best[i] = min(cand, key=lambda c: c[0])
    return best[n][1] if n in best else [t[i:i + limit] for i in range(0, n, limit)]


def units(s):
    """直排時佔的字數：連續半形英數橫躺，只佔一半。"""
    return sum(.56 if c.isascii() else 1 for c in s)


def blob(cx, cy, a, b, p=2.5, n=40):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + a * math.copysign(abs(c) ** (2 / p), c), cy + b * math.copysign(abs(s) ** (2 / p), s)))
    return pts


def path(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def burst(cx, cy, a, b):
    n, pts = 22, []
    for i in range(n * 2):
        t = math.pi * i / n
        k = 1.0 if i % 2 else 1.2 + .09 * math.sin(i * 2.4)
        pts.append((cx + a * k * math.cos(t), cy + b * k * math.sin(t)))
    return pts


def tail(cx, cy, a, b, tx, ty):
    """從框邊伸向說話者的尾巴。"""
    ang = math.atan2((ty - cy) / b, (tx - cx) / a)
    ex, ey = cx + a * math.cos(ang), cy + b * math.sin(ang)
    d = math.hypot(tx - ex, ty - ey)
    if d < 8 or math.hypot(tx - cx, ty - cy) < math.hypot(ex - cx, ey - cy):
        return ""
    far = min(d, 62) / d
    tx, ty = ex + (tx - ex) * far, ey + (ty - ey) * far
    w = .15 if min(a, b) > 60 else .22
    p = [(cx + .93 * a * math.cos(ang + s * w), cy + .93 * b * math.sin(ang + s * w)) for s in (-1, 1)]
    return f"M{p[0][0]:.1f} {p[0][1]:.1f}L{tx:.1f} {ty:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}Z"


def measure(t):
    """文字方塊的半寬、半高，和換好行的文字。"""
    k, o = t["k"], t["o"]
    fs = float(o.get("f", FS[k]))
    lines = wrap(t["t"], int(o.get("n", {"旁": 13, "機": 11, "喊": 6, "音": 9}.get(k, 8))))
    lh = 1.22 if k != "音" else 1.05
    tw, th = len(lines) * fs * lh, max(map(units, lines)) * fs * 1.0
    pad = {"旁": (11, 14), "機": (16, 18), "念": (0, 0), "音": (0, 0)}.get(k)
    grow = 1.2 if len(lines) > 1 else 1.12
    a, b = (tw / 2 + pad[0], th / 2 + pad[1]) if pad else (tw / 2 * grow + 15, th / 2 * grow + 13)
    return a, b, fs, lines


def auto_place(c):
    """沒有寫位置的對話框：從右上往左排，高低錯開；只有一個時放在說話者的另一側。"""
    free = [t for t in c["text"] if t["x"] is None]
    n = len(free)
    for i, t in enumerate(free):
        if n == 1:
            t["x"] = .1 if t["k"] != "旁" and t["tail"] and t["tail"][0] > .55 else .9
        else:
            t["x"] = .9 - .8 * i / (n - 1)
        t["y"] = 0 if i % 2 == 0 else .2


def settle(page):
    """算出每個對話框的位置：留在自己的格子附近，彼此不重疊。"""
    items = []
    for r in page["rows"]:
        for c in r["cells"]:
            x0, y0, x1, y1 = c["box"]
            auto_place(c)
            for t in c["text"]:
                a, b, *_ = measure(t)
                edge = 24 if t["k"] == "喊" else 12
                lim = (max(x0 + a - edge, a + 8), min(x1 - a + edge, W - a - 8), max(y0 + b - edge, b + 8), min(y1 - b + edge, H - b - 8))
                t["pos"] = [x0 + t["x"] * (x1 - x0), y0 + t["y"] * (y1 - y0)]
                if t["k"] != "音":
                    items.append((t, a, b, lim))
    fit = lambda v, lo, hi: (lo + hi) / 2 if lo > hi else min(max(v, lo), hi)
    for _ in range(60):
        moved = False
        for i, (t, a, b, lim) in enumerate(items):
            p = t["pos"]
            p[:] = fit(p[0], *lim[:2]), fit(p[1], *lim[2:])
            for u, a2, b2, lim2 in items[:i]:
                q = u["pos"]
                dx, dy = a + a2 + 6 - abs(p[0] - q[0]), b + b2 + 6 - abs(p[1] - q[1])
                if dx > 0 and dy > 0:
                    ax, m = (0, dx) if dx < dy else (1, dy)
                    s = m / 2 + .5 if p[ax] >= q[ax] else -m / 2 - .5
                    p[ax] += s
                    q[ax] -= s
                    moved = True
        if not moved:
            break
    for t, a, b, _ in items:  # 最後一定要留在頁面裡
        t["pos"] = [fit(t["pos"][0], a + 8, W - a - 8), fit(t["pos"][1], b + 8, H - b - 8)]


def balloon(c, t):
    x0, y0, x1, y1 = c["box"]
    k, o = t["k"], t["o"]
    a, b, fs, lines = measure(t)
    cx, cy = t["pos"]
    to = (x0 + t["tail"][0] * (x1 - x0), y0 + t["tail"][1] * (y1 - y0)) if t["tail"] else None
    d = back = ""
    if k in "說喊":
        d = path(blob(cx, cy, a, b) if k == "說" else burst(cx, cy, a, b))
        if to:
            back = tail(cx, cy, a, b, *to)
    elif k == "心":
        d = path(blob(cx, cy, a, b, 2.2))
        if to:
            ang = math.atan2(to[1] - cy, to[0] - cx)
            for r, q in ((9, 16), (5.5, 34)):
                px, py = cx + (a + q) * math.cos(ang), cy + (b + q) * math.sin(ang)
                back += f"M{px-r:.1f} {py:.1f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"
    elif k in "旁機":
        r = 14 if k == "機" else 0
        d = (f"M{cx-a+r:.1f} {cy-b:.1f}H{cx+a-r:.1f}L{cx+a:.1f} {cy-b+r:.1f}V{cy+b-r:.1f}L{cx+a-r:.1f} {cy+b:.1f}"
             f"H{cx-a+r:.1f}L{cx-a:.1f} {cy+b-r:.1f}V{cy-b+r:.1f}Z")
    svg = f'<g class="{KINDS[k]}"><path d="{back}{d}"/><path class="in" d="{back}{d}"/></g>' if d else ""
    st = f"left:{cx/10:.2f}%;top:{cy/H*100:.2f}%;font-size:{fs/10:.2f}cqw"
    if "r" in o:
        st += f";rotate:{o['r']}deg"
    if "c" in o:
        st += f";color:{o['c']}"
        h = o["c"].lstrip("#")
        h = "".join(x * 2 for x in h) if len(h) == 3 else h
        if sum(int(h[i:i + 2], 16) for i in (0, 2, 4)) > 420:  # 淺色字要深色描邊
            st += ";-webkit-text-stroke-color:#14161f"
    html = f'<p class="{KINDS[k]}" style="{st}">' + "<br>".join(e(x) for x in lines) + "</p>"
    return svg, html, (cx - a, cy - b, cx + a, cy + b)


def picture(c, up, eager):
    x0, y0, x1, y1 = c["box"]
    w, h = x1 - x0, y1 - y0
    clip = ",".join(f"{(x-x0)/w*100:.2f}% {(y-y0)/h*100:.2f}%" for x, y in c["poly"])
    box = f"left:{x0/10:.2f}%;top:{y0/H*100:.2f}%;width:{w/10:.2f}%;height:{h/H*100:.2f}%;clip-path:polygon({clip})"
    if c["bg"]:
        box += f";background:{c['bg']}"
    if c["img"] == "-":
        return f'<div style="{box}"></div>'
    rel = f"assets/img/scene/{c['img'][1:]}.webp" if c["img"][0] == "@" else f"assets/img/comic/{c['img']}.webp"
    f = ROOT / rel
    if not f.exists():
        return f'<div class="missing" style="{box}"></div>'
    iw, ih = webp_size(f)
    k = max(w / iw, h / ih) * c["z"]
    iw, ih = iw * k, ih * k
    left = min(0, max(w - iw, w / 2 - iw * c["at"][0]))
    top = min(0, max(h - ih, h / 2 - ih * c["at"][1]))
    st = f"width:{iw/w*100:.2f}%;height:{ih/h*100:.2f}%;left:{left/w*100:.2f}%;top:{top/h*100:.2f}%"
    return f'<div style="{box}"><img src="{up}{rel}" alt="" style="{st}"{"" if eager else LAZY}></div>'


LAZY = ' loading="lazy" decoding="async"'
CSS = '<link rel="stylesheet" href="{}assets/css/comic.css">\n'


def render(page, n, up="../", eager=False):
    layout(page)
    settle(page)
    pics, svgs, texts = "", "", ""
    for r in page["rows"]:
        for c in r["cells"]:
            pics += picture(c, up, eager)
    for r in page["rows"]:
        for c in r["cells"]:
            if c["img"] != "-" or c["bg"]:
                svgs += f'<path class="edge" d="{path(c["poly"])}"/>'
    for r in page["rows"]:
        for c in r["cells"]:
            for t in c["text"]:
                s, h, _ = balloon(c, t)
                svgs += s
                texts += h
    return (f'<figure class="leaf" id="p{n}" aria-label="第 {n} 頁：{e(page["alt"])}">{pics}'
            f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">{svgs}</svg>{texts}</figure>')


# ── 網頁 ─────────────────────────────────────────────
def build(B):
    """B 是 build.py。每一話一頁，外加目錄 comic.html。"""
    done = {int(f.stem[2:]): parse(f) for f in sorted(SRC.glob("ch*.txt"))}
    for i, (_, pages) in list(done.items()):  # 圖還沒畫齊的話先不上架
        lack = [c["img"] for p in pages for r in p["rows"] for c in r["cells"]
                if c["img"][0] not in "@-" and not (ROOT / f"assets/img/comic/{c['img']}.webp").exists()]
        if lack and not os.environ.get("COMIC_ALL"):
            print(f"漫畫第 {i} 話還缺 {len(lack)} 張圖，先略過")
            del done[i]
            (ROOT / f"comic/ch{i:02d}.html").unlink(missing_ok=True)
    if not done:
        return
    order = sorted(done)
    items = ""
    for i in order:
        n, c = B.NOVEL[i - 1], B.D.CHAPTERS[i - 1]
        intro, pages = done[i]
        k = order.index(i)
        name = lambda j: f'第{B.NOVEL[j - 1]["no"][1:-1]}話'
        link = lambda j, rel, label: f'<a rel="{rel}" href="ch{j:02d}.html"><span>{label}</span>{e(name(j))}　{e(B.NOVEL[j - 1]["title"])}</a>'
        prev = link(order[k - 1], "prev", "上一話") if k else '<a rel="prev" href="../comic.html"><span>漫畫</span>回到目錄</a>'
        nxt = link(order[k + 1], "next", "下一話") if k + 1 < len(order) else '<a rel="next" href="../comic.html"><span>漫畫目前畫到這裡</span>回到目錄</a>'
        body = f"""
<div class="comic-head"><p>{name(i)}</p><h1>{e(n["title"])}</h1>
<p class="how">由右往左、由上往下讀。<a href="../read/ch{i:02d}.html">讀這一章的小說</a></p></div>
<div class="leaves">{"".join(render(p, j, eager=j == 1) for j, p in enumerate(pages, 1))}</div>
<nav class="pn" aria-label="換一話">{prev}{nxt}</nav>
"""
        B.page(f"comic/ch{i:02d}.html", f"漫畫 {name(i)}　{n['title']}｜時序紀行", intro or c["blurb"], body, "comic", 1, "comic", script=CSS.format("../"))
        first = pages[0]
        items += (f'<li><a href="comic/ch{i:02d}.html"><div class="thumb">{render(first, 0, "", False).replace(" id=" + chr(34) + "p0" + chr(34), "")}</div>'
                  f'<span class="no">{name(i)}</span><strong>{e(n["title"])}</strong><span>{len(pages)} 頁</span></a></li>')
    total = sum(len(p) for _, p in done.values())
    body = f"""
<div class="wrap page-head"><h1>漫畫</h1>
<p>把小說改編成漫畫，一章一話，挑每章最重要的幾場戲來畫。目前有 {len(order)} 話、共 {total} 頁，畫到{B.NOVEL[order[-1] - 1]["no"]}。由右往左讀。</p></div>
<ol class="wrap issues">{items}</ol>
"""
    B.page("comic.html", "漫畫｜時序紀行", "《時序紀行》改編漫畫，一章一話，網頁上直接看。", body, "comic", script=CSS.format(""))
