"""英文版（輸出在 en/）。由 build.py 呼叫；頁面骨架、路線圖與中文版共用。"""
import re
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content/en"
sys.path.insert(0, str(SRC))
import site_en as S  # noqa: E402

N_EN = 5  # 已翻譯的章數
NOTICE = ("The original novel is written in Traditional Chinese. This English version is a translation, "
          "so some passages may be inaccurate, and it is updated more slowly than the original.")
ONLY_ZH = "The remaining chapters are currently available only in Chinese."


def curly(t):
    """直引號轉成彎引號。"""
    t = re.sub(r'(^|[\s(\[—–\'‘])"', r"\1“", t).replace('"', "”")
    t = re.sub(r"(^|[\s(\[—–“])'(?=\w|\.\.\.)", r"\1‘", t).replace("'", "’")
    return t.replace("...", "…")


T = lambda t: e(curly(t))


def load_people():
    out, group = {}, []
    for line in (SRC / "people.txt").read_text("utf-8").splitlines():
        cols = line.split("|")
        if line.startswith("@"):
            group.append([cols[0][1:]] + cols[1:])
        else:
            out[cols[0]] = dict(zip(("name", "role", "home", "echo", "text", "quote", "note"), (cols[1:] + [""] * 7)[:7]))
    return out, {g[0]: g[1:] for g in group}


def load_chapters(novel):
    """讀英文正文並確認節數、段數和中文版一致。"""
    chs = []
    for i in range(1, N_EN + 1):
        secs = []
        for line in (SRC / f"ch{i:02d}.txt").read_text("utf-8").splitlines():
            if m := re.match(r"# (\d+) (.+)", line):
                secs.append((m[2], []))
            elif line.strip():
                secs[-1][1].append(line.strip())
        zh = [len(s["p"]) for s in novel[i - 1]["sections"]]
        assert [len(p) for _, p in secs] == zh, f"第{i}章英文段數和中文不一致"
        chs.append(secs)
    return chs


def build(B):
    D, NOVEL, page = B.D, B.NOVEL, B.page
    P, G = load_people()
    CH = load_chapters(NOVEL)
    leads = D.LEADS
    everyone = leads + [p for g in D.GROUPS for p in g[3]] + [p for g in D.LATER for p in g[1]]
    missing = [p["id"] for p in everyone if p["id"] not in P]
    assert not missing, f"缺少英文角色介紹：{missing}"
    norm = lambda t: re.sub(r"\W", "", t).lower()
    for p in everyone:
        q = p.get("quote")
        assert bool(q) == bool(P[p["id"]]["quote"]), f"英文台詞缺漏：{p['id']}"
        if q and q[0] <= N_EN:
            body = norm(" ".join(x for _, ps in CH[q[0] - 1] for x in ps))
            assert norm(P[p["id"]]["quote"]) in body, f"英文第{q[0]}章找不到台詞：{p['id']}"
    A = "../assets"
    sheet = '<dialog id="sheet"><button type="button" aria-label="Close">Close</button><img alt=""></dialog>'
    notice = f'<p class="notice" role="note"><strong>About this translation.</strong> {NOTICE}'
    href = lambda i, up="": f"{up}read/ch{i:02d}.html" if i <= N_EN else f"{up}../read/ch{i:02d}.html"
    zh_attr = lambda i: "" if i <= N_EN else ' hreflang="zh-Hant"'

    # 首頁
    cards = "".join(
        f'<a class="lead" href="characters.html#{p["id"]}"><img src="{A}/img/cast/{p["id"]}.webp" alt="" loading="lazy">'
        f'<strong>{P[p["id"]]["name"]}</strong><span>{T(P[p["id"]]["role"])}</span></a>' for p in leads)
    stops = [dict(href=href(i), no=f"Chapter {i}", title=curly(S.TITLES[i - 1]), when=c[0], where=curly(c[1]), blurb=curly(c[3])) for i, c in enumerate(S.CHAPTERS[:N_EN], 1)]
    assert len(S.CHAPTERS) == len(S.TITLES) == len(NOVEL)
    page("en/index.html", "CHRONICLE ZERO", "On the day he failed his entrance exams, he was accepted by an academy that isn't on any map. "
         "A long-form fantasy novel from Taiwan, with trailer, characters and theme songs.", f"""
<section class="hero">
<video autoplay muted loop playsinline poster="{A}/img/scene/z1.webp" aria-hidden="true"><source src="{A}/media/hero.mp4" type="video/mp4"></video>
<div class="hero-in">
<h1>CHRONICLE ZERO<span lang="zh-Hant">時序紀行</span></h1>
<p>From a summer of failure to a knock on a winter window</p>
<div class="acts"><a class="btn solid" id="start" href="read/ch01.html">Start with Chapter 1</a><a class="btn" href="#pv">Watch the trailer</a></div>
</div>
</section>
<div class="notice-wrap">{notice} <a href="../index.html" hreflang="zh-Hant">Read the original in Chinese</a>.</p></div>

<section class="dark pv" id="pv">
<div class="wrap">
<video controls preload="none" playsinline poster="{A}/img/scene/c2.webp"><source src="{A}/media/pv.mp4" type="video/mp4"></video>
<p class="under">Trailer, 1 min 22 s. Japanese voices, Traditional Chinese subtitles. <a href="media.html#anime">Kyoto arc trailer, openings and endings</a></p>
</div>
</section>

<section class="wrap intro">
<h2>He didn’t get into a single university. Then an academy that isn’t on any map accepted him.</h2>
<div>
<p>August 2027. Lin Yu-Chen is eighteen, and he has just failed his university entrance exams. That same day he receives a letter of acceptance from the Astra International Academy of Chronology in Berlin. Its students come from all over the world, make contracts with the “Echoes” left behind by history, myth and legend, and use them to observe and repair time when it goes wrong.</p>
<p>He has no family background and no record of magical power, and can’t even beat the academy’s cleaning construct. The Dean had only one reason for recommending him: he knows what he doesn’t know.</p>
</div>
</section>

<section class="wrap" id="route">
<div class="head"><h2>The first five chapters, and the places they went</h2>
<p>{ONLY_ZH}</p></div>
{B.atlas("../", S.SPOTS, [(1, N_EN, S.PART1[0], S.PART1[1], "cover1", "", "")], stops, dict(read="Read this chapter", world="Whole world", mine="Yu-Chen’s journey", other="Elsewhere at the same time", map="World map with the places of each chapter", cover="Enlarge cover"))}
</section>

<section class="dark cast-strip">
<div class="wrap"><div class="head"><h2>The people</h2><a href="characters.html">See all characters</a></div>
<div class="leads">{cards}</div></div>
</section>

<section class="wrap songs-teaser">
<div class="head"><h2>Theme songs</h2><a href="media.html#op">Lyrics and videos</a></div>
<div class="two">
<figure><img src="{A}/img/scene/op-s.webp" alt="Yu-Chen and Alice in front of a golden clock" loading="lazy"><figcaption><strong lang="ja">まだ見ぬ明日へ</strong><span>Opening theme, “To the Tomorrow We Haven’t Seen”, 4 min 05 s</span><audio controls preload="none" src="{A}/media/op.mp3"></audio></figcaption></figure>
<figure><img src="{A}/img/scene/ed-s.webp" alt="Yu-Chen and Alice sitting by the window at sunset" loading="lazy"><figcaption><strong lang="ja">十二時半の約束</strong><span>Ending theme, “The Promise at Twelve Thirty”, 4 min</span><audio controls preload="none" src="{A}/media/ed.mp3"></audio></figcaption></figure>
</div>
</section>
""", "home", 1, cls="home", lang="en")

    # 閱讀頁
    for i, secs in enumerate(CH, 1):
        c, zh, title, no = D.CHAPTERS[i - 1], NOVEL[i - 1], S.TITLES[i - 1], f"Chapter {i}"
        words = sum(len(p.split()) for _, ps in secs for p in ps)
        left = [x for x in D.ILLUST if x[0] == i and (ROOT / f"assets/img/scene/{x[2]}.webp").exists()]
        toc = "".join(f'<li><a href="#s{j}">{T(t)}</a></li>' for j, (t, _) in enumerate(secs, 1))
        html = ""
        for j, ((t, ps), z) in enumerate(zip(secs, zh["sections"]), 1):
            out = ""
            for p, zp in zip(ps, z["p"]):
                cls = B.para_class(zp)
                out += f'<p{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{T(p)}</p>'
                for x in [x for x in left if zp.startswith(x[1])]:
                    left.remove(x)
                    out += B.illust(x[2], S.ILLUST[x[2]], "../../", "Enlarge illustration")
            html += f'<section id="s{j}"><h2><span>{j}</span>{T(t)}</h2>{out}</section>\n'
        assert not left, f"英文第{i}章的插圖找不到段落：{left}"
        epi = f"<blockquote>{T(S.EPIGRAPHS[i])}</blockquote>" if i in S.EPIGRAPHS else ""
        prev = f'<a rel="prev" href="ch{i-1:02d}.html"><span>Previous</span>{T(S.TITLES[i-2])}</a>' if i > 1 else "<span></span>"
        nxt = (f'<a rel="next" href="ch{i+1:02d}.html"><span>Next</span>{T(S.TITLES[i])}</a>' if i < N_EN else
               f'<a rel="next" href="../index.html#route"><span>{ONLY_ZH}</span>Back to the chapters</a>')
        style = ";".join(f"--{k.replace('_', '-')}:{c[k]}" for k in ("paper", "ink", "accent", "cover", "cover_ink"))
        page(f"en/read/ch{i:02d}.html", f"Chapter {i}: {curly(title)} | CHRONICLE ZERO", curly(S.CHAPTERS[i - 1][3]), f"""
<div class="cover">
<img src="../../assets/img/scene/{c["img"]}.webp" alt="{T(S.CHAPTERS[i - 1][2])}">
<div class="cover-in">
<h1><span class="no">{no}</span>{T(title)}</h1>
<div class="cover-side">{epi}<p class="meta">{S.CHAPTERS[i - 1][0]}<br>{S.CHAPTERS[i - 1][1]}<br>About {round(words, -2):,} words</p></div>
</div>
</div>
<div class="bar" id="bar">
<details class="toc"><summary>{no}　<span id="here">{len(secs)} sections</span></summary><ol>{toc}</ol></details>
<div class="tools">
<button type="button" data-size="-1" aria-label="Smaller text">A−</button><button type="button" data-size="1" aria-label="Larger text">A+</button>
<button type="button" id="theme" aria-pressed="false">Night</button>
</div>
<i id="prog"></i>
</div>
<div class="notice-wrap">{notice} <a href="../../read/ch{i:02d}.html" hreflang="zh-Hant">Read this chapter in Chinese</a>.</p></div>
<article class="text" data-ch="{i}" data-no="{no}">
{html}</article>
<nav class="pn" aria-label="Chapters">{prev}{nxt}</nav>
{sheet}
""", "story", 2, "read", style, B.PRE, lang="en")

    # 角色
    def person(p, lead=False):
        i, t = p["id"], P[p["id"]]
        facts = "".join(f"<div><dt>{k}</dt><dd>{T(v)}</dd></div>" for k, v in (("Role", t["role"]), ("From", t["home"]), ("Echo", t["echo"])) if v)
        quote = pic = ""
        if t["quote"]:
            ch = p["quote"][0]
            note = f'<small>{T(t["note"])}</small>' if t["note"] else ""
            quote = f'<blockquote>“{T(t["quote"])}”{note}<cite><a href="{href(ch)}"{zh_attr(ch)}>Chapter {ch}{"" if ch <= N_EN else " (in Chinese)"}</a></cite></blockquote>'
        if (ROOT / f"assets/img/cast/{i}.webp").exists():
            pic = (f'<a class="pic" href="{A}/img/sheet/{i}.webp" data-sheet aria-label="Enlarge the portrait of {T(t["name"])}">'
                   f'<img src="{A}/img/cast/{i}.webp" alt="{T(t["name"])}" loading="lazy" width="600" height="750"></a>\n')
        return f"""<article class="person{' is-lead' if lead else ''}" id="{i}">
{pic}<div class="bio"><h3>{T(t["name"])}<span lang="zh-Hant">{p["name"]}</span></h3>
<p>{T(t["text"])}</p>
{quote}
<dl>{facts}</dl></div></article>"""

    items = []
    for tid, _, name, groups in B.cast_tabs():
        html, n = "", sum(len(g[4]) for g in groups)
        title = lambda g: G[g[0]][0] if g[0] in G else g[2]
        if len(groups) > 1 and tid != "main":
            html += '<nav class="wrap jump" aria-label="Groups">' + "".join(f'<a href="#{g[0]}">{title(g)}</a>' for g in groups) + "</nav>"
        for g in groups:
            if g[0] == "leads":
                html += f'<section class="wrap" id="leads" aria-label="Main characters"><div class="lead-list">{"".join(person(p, True) for p in g[4])}</div></section>'
            else:
                desc = f"<p>{T(G[g[0]][1])}</p>" if g[0] in G and G[g[0]][1] else ""
                html += (f'<section class="wrap group" id="{g[0]}"><div class="head"><h2>{title(g)}</h2>{desc}</div>'
                         f'<div class="people">{"".join(person(p) for p in g[4])}</div></section>')
        items.append((tid, name, f"{n} people", html))
    out = (f'<div class="wrap page-head"><h1>Characters</h1><p>All {len(everyone)} people who appear up to Chapter {len(NOVEL)}. Choose a group, then select a picture to see the full portrait. '
           f'The descriptions contain spoilers for later chapters.</p></div>' + B.tabs(items, "Character groups") + sheet)
    page("en/characters.html", "Characters | CHRONICLE ZERO", "Lin Yu-Chen, Alice, Kujo Shiran, Table Seven, the student council and the professors.", out, "cast", 1, lang="en")

    # 世界
    rules = "".join(f"<div><h3>{T(a)}</h3><p>{T(b)}</p></div>" for a, b in S.RULES)
    steps = "".join(f"<li><h3>{a}</h3><p>{T(b)}</p></li>" for a, b in S.STEPS)
    depts = "".join(f'<tr><th scope="row"><i style="background:{z[2]}"></i>{n}</th><td>{cn}</td><td>{T(d)}</td><td>{h}</td></tr>'
                    for (n, cn, d, h), z in zip(S.DEPTS, D.DEPTS))
    echoes = ""
    for p in leads + [p for g in D.GROUPS for p in g[3]]:
        t = P[p["id"]]
        if t["echo"]:
            a, b = t["echo"].split(": ", 1)
            echoes += f'<tr><th scope="row"><a href="characters.html#{p["id"]}">{t["name"]}</a></th><td>{T(a)}</td><td>{T(b[0].upper() + b[1:])}</td></tr>'
    places = ""
    for k, *_ in D.PLACES:
        n, w, t = S.PLACES[k]
        places += (f'<figure><a href="{A}/img/scene/{k}.webp" data-sheet aria-label="Enlarge: {T(n)}"><img src="{A}/img/scene/{k}-s.webp" alt="{T(n)}" loading="lazy" width="720" height="411"></a>'
                   f'<figcaption><strong>{T(n)}</strong><span>{T(w)}</span>{T(t)}</figcaption></figure>')
    page("en/world.html", "World | CHRONICLE ZERO", "The Astra International Academy of Chronology, contracts and Echoes, and the six departments.", f"""
<div class="world-hero"><img src="{A}/img/scene/c2.webp" alt="The Astra International Academy of Chronology in the morning mist"><div class="wrap"><h1>Astra International Academy of Chronology</h1><p lang="zh-Hant">阿斯特拉國際時序學院</p></div></div>
<section class="wrap split"><h2>A school that looks after time</h2><div class="prose">
<p>The academy is hidden deep in the Grunewald forest in Berlin, and nobody can say for certain any more how it began. It is no ordinary school of magic. Its work is to observe, study and protect history, and to repair it when it goes wrong.</p>
<p>Its crest shows an open book and a clock without hands: knowledge, history, and a future that has not been decided yet.</p></div></section>
<section class="wrap"><h2>Five principles that are not up for negotiation</h2><div class="rules">{rules}</div></section>
<section class="dark"><div class="wrap"><div class="head"><h2>Contracts</h2><p>Historical figures, myths, legends and spirits leave “Echoes” behind in time. Someone who makes a contract with an Echo is called a contractor. It takes four steps, and none of them can be skipped.</p></div>
<ol class="steps">{steps}</ol></div></section>
<section class="wrap"><div class="head"><h2>Every ability has something it cannot do</h2><p>Students and teachers who already have a contract, without anything from later in the story.</p></div>
<div class="scroll"><table><thead><tr><th scope="col">Contractor</th><th scope="col">Echo and ability</th><th scope="col">What it can and cannot do</th></tr></thead><tbody>{echoes}</tbody></table></div></section>
<section class="wrap"><div class="head"><h2>Six departments</h2><p>Every uniform is a long robe in blue-black. The thin line on the cuffs and lining tells the departments apart.</p></div>
<div class="scroll"><table class="depts"><thead><tr><th scope="col">Department</th><th scope="col">Color</th><th scope="col">What it studies</th><th scope="col">Head</th></tr></thead><tbody>{depts}</tbody></table></div></section>
<section class="wrap split"><h2>Two white robes</h2><div class="prose"><p>The President and the Chair of the Disciplinary Committee wear ivory white. The clockwork pattern on the President’s robe is gold, with a short cape on the right shoulder and the white eagle of her family. The Chair’s is silver, with a black and silver armband on the left arm and side panels that can be fastened up for duty.</p>
<p>The two robes are equal in rank. As for everyone else, no amount of talent will change your clothes for you. Specially granted attire has to pass a review, and it brings no extra authority.</p></div></section>
<section class="wrap" id="places"><div class="head"><h2>The places they went</h2><p>In story order. Select a picture to enlarge it.</p></div><div class="places">{places}</div></section>
{sheet}
""", "world", 1, lang="en")

    # 插圖
    out, total = "", 0
    for i in range(1, N_EN + 1):
        ps = [p for s in NOVEL[i - 1]["sections"] for p in s["p"]]
        pics = sorted((x for x in D.ILLUST if x[0] == i), key=lambda x: next(j for j, p in enumerate(ps) if p.startswith(x[1])))
        total += len(pics)
        figs = "".join(B.gallery_item(x[2], curly(S.ILLUST[x[2]]), f"read/ch{i:02d}.html#{x[2]}", "Go to this scene", "../", "Enlarge illustration") for x in pics)
        out += (f'<section class="wrap group" id="ch{i}"><div class="head"><h2><span class="no">Chapter {i}</span>{T(S.TITLES[i - 1])}</h2></div>'
                f'<div class="places arts">{figs}</div></section>')
    page("en/gallery.html", "Art | CHRONICLE ZERO", "Illustrations from the novel, chapter by chapter.",
         f'<div class="wrap page-head"><h1>Illustrations</h1><p>The {total} illustrations from the first {N_EN} chapters. Select a picture to enlarge it. '
         f'The later chapters, and their illustrations, are on the <a href="../gallery.html" hreflang="zh-Hant">Chinese page</a>.</p></div>{out}{sheet}', "gallery", 1, lang="en")

    # 影音
    songs = B.lyrics()
    ly = []
    for zs, es in zip(songs, S.LYRICS):
        assert [len(l) for _, l in zs] == [len(l) for _, l in es], "英文歌詞行數和日文不一致"
        ly.append("".join(f"<h4>{h}</h4>" + "".join(f'<p><span lang="ja">{e(ja)}</span>{T(en)}</p>' for (ja, _), en in zip(zl, el))
                          for (_, zl), (h, el) in zip(zs, es)))
    stills = "".join(f'<a href="{A}/img/scene/{k}.webp" data-sheet><img src="{A}/img/scene/{k}-s.webp" alt="{T(t)}" loading="lazy"><span>{T(t)}</span></a>'
                     for (k, _), t in zip(D.STILLS, S.STILLS))
    vid = lambda src, poster: f'<video controls preload="none" playsinline poster="{A}/img/scene/{poster}.webp"><source src="{A}/media/{src}.mp4" type="video/mp4"></video>'
    song = lambda src, ja, info, lyr: f"""<section class="wrap song" id="{src}"><div>{vid(src, src)}
<h2 lang="ja">{ja}</h2><p>{info}</p><audio controls preload="none" src="{A}/media/{src}.mp3"></audio>
<p><a href="{A}/media/{src}.mp3" download>Download MP3</a></p></div><details class="lyrics" open><summary>Lyrics</summary>{lyr}</details></section>"""
    a, b, _, _ = D.ARC
    kyoto = B.song_head("Second set: the Kyoto arc", f"Chapters {a} to {b}, which are only in Chinese for now", D.ARC[3], "Cover of the Kyoto arc", "../") + "".join(
        song(x[0], x[1], T(i), l) for x, i, l in zip(D.SONGS2, S.SONGS2, ly[2:])) if D.SONGS2 else ""
    page("en/media.html", "Media | CHRONICLE ZERO", "Trailers, opening and ending themes, lyrics and scenes.", f"""
<section class="dark media-top"><div class="wrap"><h1>Media</h1>
<div class="pvs anime" id="anime"><figure>{vid("pv", "b4")}<figcaption><strong>Trailer: Enrollment arc</strong>1 min 22 s, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-kyoto-2", "an-pv-kyoto")}<figcaption><strong>Trailer: Kyoto arc</strong>1 min 39 s, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("op-anime", "an-op")}<figcaption><strong>Enrollment arc opening, <span lang="ja">まだ見ぬ明日へ</span></strong>1 min 30 s, Japanese and Chinese lyrics</figcaption></figure>
<figure>{vid("ed-anime", "an-ed")}<figcaption><strong>Enrollment arc ending, <span lang="ja">十二時半の約束</span></strong>1 min 30 s, Japanese and Chinese lyrics</figcaption></figure>
<figure>{vid("op2-anime", "an-op2")}<figcaption><strong>Kyoto arc opening, <span lang="ja">その名を呼べ</span></strong>1 min 30 s, Japanese and Chinese lyrics</figcaption></figure>
<figure>{vid("ed2-anime", "an-ed2")}<figcaption><strong>Kyoto arc ending, <span lang="ja">おかえりを言わせて</span></strong>1 min 30 s, Japanese and Chinese lyrics</figcaption></figure></div>
<h2 class="vn-head">Visual novel style trailers</h2>
<div class="pvs vn"><figure>{vid("pv-vn-table7", "t7-key")}<figcaption><strong>Trailer: Table Seven</strong>1 min 55 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-kyoto-2", "i79")}<figcaption><strong>Trailer: Kyoto arc</strong>2 min 5 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-delorme", "d-key")}<figcaption><strong>Character trailer: Mathias Delorme</strong>1 min 48 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-shiran", "s-key")}<figcaption><strong>Character trailer: Kujo Shiran</strong>2 min 2 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-kongming", "k-key")}<figcaption><strong>Character trailer: Zhuge Kongming</strong>1 min 43 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-oliver", "o-key")}<figcaption><strong>Character trailer: Oliver Bennett</strong>2 min 18 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure>
<figure>{vid("pv-vn-shiraume", "b-key")}<figcaption><strong>Character trailer: Kujo Shiraume</strong>2 min 20 s, visual novel style, Japanese voices, Chinese subtitles</figcaption></figure></div></div></section>
{B.song_head("First set: the Enrollment arc", "Chapters 1 to 10", "cover1", "Cover of the Enrollment arc", "../")}
{song("op", "まだ見ぬ明日へ", "Opening theme, “To the Tomorrow We Haven’t Seen”. From Yu-Chen’s point of view.", ly[0])}
{song("ed", "十二時半の約束", "Ending theme, “The Promise at Twelve Thirty”. From Alice’s point of view.", ly[1])}
{kyoto}
<section class="wrap"><div class="head"><h2>Scenes from the trailer</h2></div><div class="stills">{stills}</div></section>
{sheet}
""", "media", 1, cls="on-dark", lang="en")
