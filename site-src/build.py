#!/usr/bin/env python3
"""Build the portfolio site from ../portfolio.json.

Usage: python3 build.py [output_dir]   (default: ../docs, which GitHub Pages serves)
No dependencies. Facts (numbers, links, roles) come from portfolio.json;
the longer prose for each page lives in this file.
"""
import hashlib
import html
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE.parent / "portfolio.json").read_text())
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "docs"
P = DATA["person"]
PROJ = {p["id"]: p for p in DATA["projects"]}
L = P["links"]
e = html.escape

NAV = [("Work", "work/"), ("How I build", "how-i-build/"), ("Writing", L["blog"]), ("Hire me", "hire/")]


def arrow(direction="right"):
    return (f'<svg class="arrow-icon {direction}" width="20" height="20" viewBox="0 0 24 24" '
            'aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16m-7-7 7 7-7 7"/></svg>')


GITHUB = """<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
<path d="M12 .6a11.7 11.7 0 0 0-3.7 22.8c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.4-1.3-1.7-1.3-1.7-1-.8.1-.8.1-.8 1.2.1 1.8 1.2 1.8 1.2 1.1 1.9 2.8 1.4 3.5 1.1.1-.8.4-1.3.8-1.6-2.6-.3-5.4-1.3-5.4-5.8 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.6 11.6 0 0 1 5.9 0c2.2-1.5 3.2-1.2 3.2-1.2.7 1.7.3 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.5-2.7 5.5-5.3 5.8.4.4.8 1.1.8 2.2v3.2c0 .3.2.7.8.6A11.7 11.7 0 0 0 12 .6Z"/></svg>"""
LINKEDIN = """<svg width="19" height="19" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
<path fill-rule="evenodd" d="M3 1h18q2 0 2 2v18q0 2-2 2H3q-2 0-2-2V3q0-2 2-2Zm1.5 8v10.5h3.2V9zm1.6-5.1a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 1 0 0-3.8ZM10 9v10.5h3.3v-5.2c0-1.5.4-2.7 2-2.7 1.6 0 1.7 1.4 1.7 2.8v5.1h3.3v-5.8c0-2.9-.6-4.9-3.9-4.9-1.6 0-2.6.9-3.1 1.7V9Z"/></svg>"""


def page(path, title, body, desc, current="", full=False):
    depth = len(path.split("/")) if path else 0
    root = "../" * depth
    canonical = L["site"] + (path + "/" if path else "")
    nav = []
    for label, href in NAV:
        url = href if href.startswith("http") else root + href
        cur = ' aria-current="page"' if href == current else ""
        cls = ' class="nav-cta"' if href == "hire/" else ""
        icon = arrow("up-right") if href in ("hire/", L["blog"]) else ""
        nav.append(f'<a href="{url}"{cur}{cls}>{label}{icon}</a>')
    if not full:
        body = f'<div class="wrap"><div class="page-shell">{body}</div></div>'
    art_filter = """
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<defs>
  <filter id="ink" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <!-- Convert the monochrome paper to transparency, retaining the original ink contrast. -->
    <feColorMatrix values="0 0 0 0 0
                           0 0 0 0 0
                           0 0 0 0 0
                           -.223 -.751 -.076 1.025 0"/>
  </filter>
</defs>
</svg>""" if 'line-art' in body else ""
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:image" content="{L['site']}assets/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Dmitri Dmitriev, product engineer building AI agents and internal tools">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<link rel="preload" href="{root}assets/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" type="image/svg+xml" href="{root}favicon.svg?v=dd">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>{art_filter}
<a class="skip" href="#content">Skip to content</a>
<header class="site"><div class="wrap mast">
<a class="wordmark" href="{root or './'}"><img src="{root}favicon.svg?v=dd" alt="" width="40" height="40">{e(P['name'])}</a>
<nav aria-label="Main">{''.join(nav)}</nav>
</div></header>
<main id="content">
{body}
</main>
<div class="wrap">
<footer class="site">
<span>{e(P['name'])} · {e(P['location'])}</span>
<a href="{L['linkedin']}">LinkedIn</a>
<a href="{L['github']}">GitHub</a>
<a href="{L['blog']}">Blog</a>
<a href="{root}portfolio.json">portfolio.json</a>
</footer>
</div>
</body>
</html>
"""
    target = OUT / path / "index.html" if path else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)


def tags(items):
    if not items:
        return ""
    return '<ul class="tags">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def autoscout_asset(filename):
    digest = hashlib.sha256((HERE / "assets" / "autoscout" / filename).read_bytes()).hexdigest()[:12]
    path = "" if filename == "index.html" else filename
    return f"../../assets/autoscout/{path}?v={digest}"


autoscout_review = autoscout_asset("index.html")
autoscout_poster = autoscout_asset("poster.jpg")
autoscout_video = autoscout_asset("review.mp4")


def links_row(p):
    names = {"code": "Code", "documentation": "Documentation", "architecture": "Architecture", "case_study": "Case study",
             "scoring_post": "Scoring write-up", "article": "Article", "video": "Video"}
    out = [f'<a href="{u}">{names[k]} ↗</a>' for k, u in p.get("links", {}).items() if u and k in names]
    if p["id"] == "autoscout":
        out[:0] = ['<a href="#demo">Watch demo · 1:15</a>', f'<a href="{autoscout_review}">Open the review →</a>']
    return '<div class="meta-row">' + "".join(out) + "</div>" if out else ""


FEATURED = {
    "autoscout": ("books",
        "I built a nightly book scout with an acquisitions editor. Since July 2026, <strong>44 of her 209 foreign rights requests</strong> were for books AutoScout showed her first."),
    "tidy-ds-toolbox": ("tools",
        "My largest project at Kido brought <strong>12 tools into one Figma plugin</strong>. Designers used it every day to check components, build documentation and turn audit notes into reports."),
}


def selected_work():
    projects = {
        "autoscout": ("books",
            "Every night, AutoScout scans <strong>40 sources in 10 languages</strong> and ranks nonfiction books for an acquisitions editor."),
        "tidy-ds-toolbox": ("tools",
            "Kido’s designers used <strong>12 tools in one Figma plugin</strong> every day to review components, write docs and run audits."),
        "tidy-guide": ("map",
            "I simplified my earlier Kido plugin so designers could save and rebuild <strong>component documentation</strong> inside the Figma file."),
    }
    cards = []
    for pid, (art, summary) in projects.items():
        project = PROJ[pid]
        title = e(project["name"].split(" (")[0])
        article = project["links"].get("article")
        href = article or f"work/{pid}/"
        action = "Read the story" if article else "Read case study"
        cards.append(f"""
<a class="project" href="{e(href)}">
<div class="drawing {art}"><img class="line-art" src="assets/{art}.webp" alt="" width="960" height="640"></div>
<h3>{title}</h3>
<p>{summary}</p>
<span class="read">{action} {arrow("up-right") if article else arrow()}</span>
</a>""")
    return "".join(cards)


def featured(root, heading="h3"):
    cards = []
    for pid, (art, summary) in FEATURED.items():
        title = PROJ[pid]["name"].split(" (")[0]
        cards.append(f"""
<a class="project" href="{root}work/{pid}/">
<div class="cover {art}">
<{heading}>{e(title)}{arrow("up-right")}</{heading}>
<img class="line-art" src="{root}assets/{art}.webp" alt="" width="960" height="640">
</div>
<p>{summary}</p>
<span class="read">Read case study {arrow()}</span>
</a>""")
    return '<div class="project-grid">' + "".join(cards) + '</div>'


def project_row(pid, root, heading="h3"):
    p = PROJ[pid]
    href = p["links"].get("article") or f"{root}work/{pid}/"
    return f"""<a class="row" href="{e(href)}">
<{heading}>{e(p['name'].split(' (')[0])}</{heading}>
<p>{e(p['one_line'])}</p>{arrow("up-right")}
</a>"""


def case_study(p, eyebrow, title, lede, main_html, kv_items, facts_html="", toc=None, next_proj=None):
    kv_rows = "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>" for k, v in kv_items)
    stack_html = f'<dt>Stack</dt><dd>{tags(p.get("stack", []))}</dd>' if p.get("stack") else ""
    toc_box = ""
    if toc:
        items = "".join(f'<li><a href="#{anchor}">{e(label)}</a></li>' for anchor, label in toc)
        toc_box = f'<details class="aside-box contents" open><summary>On this page</summary><ul class="toc">{items}</ul></details>'
    next_link = ""
    if next_proj:
        np = PROJ[next_proj]
        next_link = f'<a href="../{next_proj}/">Next: {e(np["name"])} →</a>'
    illustration = ""
    if p["id"] in FEATURED:
        art = FEATURED[p["id"]][0]
        illustration = f'<img class="case-art line-art" src="../../assets/{art}.webp" width="960" height="640" alt="">'
    return f"""
<div class="page-head case-head">
<div>
<a class="crumb" href="../">← All work</a>
<p class="eyebrow">{e(eyebrow)}</p>
<h1>{e(title)}</h1>
<p class="lede">{e(lede)}</p>
{links_row(p)}
</div>
{illustration}
</div>
{facts_html}
<div class="case-layout">
{toc_box}
<article class="case-main prose">
{main_html}
</article>
<aside class="case-aside">
<div class="aside-box">
<h2>Project details</h2>
<dl class="aside-kv">
{kv_rows}
{stack_html}
</dl>
</div>
</aside>
</div>
<nav class="case-nav" aria-label="Case study navigation">
<a href="../">← All work</a>
{next_link}
</nav>
"""


# ---------------------------------------------------------------- home
auto = PROJ["autoscout"]
home = f"""
<div class="wrap">
<div class="hero">
<div class="intro">
<a class="available" href="hire/"><span class="status-dot"></span>Available for work</a>
<h1>I build AI agents<br>&amp; <span>internal tools<svg viewBox="0 0 420 22" preserveAspectRatio="none" aria-hidden="true">
<path d="M3 16Q137 -3 314 4Q384 7 417 13Q421 14 418 16Q248 5 87 16L5 21Q-2 20 3 16Z"/></svg></span>.</h1>
<p>I’m Dmitri, a product engineer in Israel. I automate routine work for editors and designers.</p>
<a class="hero-result" href="work/autoscout/#results">
<strong>44 <small>of</small> 209</strong>
<span>foreign rights requests were for books one editor first saw in <b>AutoScout {arrow()}</b></span>
</a>
<div class="cta">
<a class="btn primary" href="#work">View my work {arrow("down")}</a>
<a class="social" aria-label="GitHub" href="{L['github']}">{GITHUB} GitHub</a>
<a class="social" aria-label="LinkedIn" href="{L['linkedin']}">{LINKEDIN} LinkedIn</a>
</div>
</div>
<img class="computer line-art" src="assets/hero.webp" width="1100" height="881" alt="Line drawing of a retro computer with a pixelated smile" fetchpriority="high">
</div>
<section id="work">
<div class="section-head"><h2>Selected work</h2><a href="work/">All work {arrow()}</a></div>
<div class="selection">{selected_work()}</div>
</section>
</div>
<section class="method">
<div class="wrap">
<div class="section-head"><h2>How I work</h2><a href="how-i-build/">The full method {arrow()}</a></div>
<ol class="steps">
<li><h3>Start with the person</h3><p>I watch the work being done and ask where it hurts. The first version removes one real step.</p></li>
<li><h3>Make it dependable</h3><p>Schema validation and evidence checks around every model call, with offline tests behind them.</p></li>
<li><h3>Measure before shipping</h3><p>New models run in shadow mode against real decisions and go live only when the numbers hold.</p></li>
</ol>
</div>
</section>
<section class="wrap closing">
<div><h2>Let’s work together.</h2><p>I’m looking for a product engineering role in AI and automation.</p></div>
<div class="cta"><a class="btn primary" href="hire/">Hiring details {arrow()}</a><a class="social" aria-label="LinkedIn" href="{L['linkedin']}">{LINKEDIN} LinkedIn</a></div>
</section>
"""
page("", "Dmitri Dmitriev, Product Engineer", home,
     "Product engineer in Israel building AI agent workflows, internal tools and integrations. Case studies with code, evals and results.", full=True)

# ---------------------------------------------------------------- work index
sm = PROJ["site-mapper"]
fg = PROJ["field-guide"]
work = f"""
<div class="page-head">
<h1>Work</h1>
<p class="lede">What I built, the decisions behind it and what I’d change.</p>
</div>
{featured('../', 'h2')}
{project_row('editorial-memory', '../', 'h2')}
{project_row('builder-kit', '../', 'h2')}
{project_row('tidy-guide', '../', 'h2')}
<div class="sub-section">
<div class="section-head"><h2>Smaller projects</h2></div>
<div class="mini-grid">
<div class="mini-card">
<div class="mini-card-head"><h3>{e(sm['name'])}</h3><span class="meta">{e(sm['dates'])}</span></div>
<p>{e(sm['one_line'])}</p>
{tags(sm.get('stack', []))}
<div class="mini-links"><a href="{sm['links']['code']}">Code ↗</a></div>
</div>
<div class="mini-card">
<div class="mini-card-head"><h3>{e(fg['name'])}</h3><span class="meta">{e(fg['dates'])}</span></div>
<p>{e(fg['one_line'])}</p>
<div class="mini-links"><a href="{fg['links']['article']}">Article ↗</a><a href="{fg['links']['code']}">Code ↗</a></div>
</div>
</div>
</div>
"""
page("work", "Work | Dmitri Dmitriev", work, "Case studies: AutoScout, Tidy DS Toolbox, editorial memory and Builder Kit.", "work/")

# ---------------------------------------------------------------- autoscout
partner = auto["partner"]
autoscout_facts = """
<div class="facts">
<div><b>44 of 209</b><span>of the editor's rights requests since July 2026 were for books AutoScout surfaced first</span></div>
<div><b>0.61 → 0.75</b><span>within-run AUC after the fit model, measured over 14 production runs</span></div>
<div><b>40</b><span>sources in ten languages, scanned every night</span></div>
<div><b>16,000+</b><span>offline tests and 29 recorded architecture decisions</span></div>
</div>
"""
autoscout_main = f"""
<h2 id="demo">From nightly scan to editorial review</h2>
<video controls playsinline preload="none" width="1280" height="720" style="display:block;width:100%;height:auto;border-radius:12px;margin-bottom:1rem"
       poster="{autoscout_poster}" aria-label="AutoScout walkthrough, 75 seconds with on-screen text" aria-describedby="demo-summary">
<source src="{autoscout_video}" type="video/mp4">
<a href="{autoscout_video}">Download the walkthrough</a>
</video>
<p id="demo-summary">On December 12, AutoScout found 18 new books in 55 minutes. The video follows the server run into the editor’s weekly review. I translated the review into English and kept five books, leaving out private records and decisions.</p>
<p>The fit score measures how closely a book matches the publisher’s preferences. <em>My Stroke of Insight</em> scored 3.9 out of 4 with one signal. <em>A World Appears</em> had three signals and scored 3.7.</p>
<p><a href="{autoscout_review}">Explore the five-book review →</a></p>

<h2 id="problem">The problem</h2>
<p>Irina's search for books was neither systematic nor regular. Most of it was whatever arrived in her inbox.
When her usual channels dried up she had to look in markets she knew less well, where it is hard to tell a book
that is doing well from one a literary agent is promoting loudly.</p>
<blockquote>"What you used to look through for three hours once a week suddenly turned out to be a sea of information.
And there's the constant FOMO that someone else will find a book you missed just because it never came into your field of view."
<footer>{e(partner['name'])}</footer></blockquote>
<p>She wanted a regular selection she could review in one place.</p>

<h2 id="what-it-does">What it does</h2>
<p>Every night AutoScout collects books from award lists, bestseller and reader charts, curated media lists,
audiobook rankings and rights announcements. It merges mentions of the same book across markets, applies her
editorial rules, writes a description for each title with its sources attached, orders the list by likely fit
and produces a review page. The run starts from a timer on a small home server at one in the morning, and the page is waiting for her behind a password when she starts work. It remembers her decisions, so a rejected book does not return as a new discovery
unless something meaningful has changed.</p>
<p>The <a href="{auto['links']['architecture']}">architecture site</a> shows how the parts connect.</p>

<h2 id="decisions">Decisions and trade-offs</h2>
<h3>Descriptions must be checkable, even if some stay empty</h3>
<p>Irina often decides from one paragraph. Early on the model sometimes had only a title and a category and
invented the rest. I added a research stage, and then a separate check in code: every cited page is fetched again
and must refer to the right book. Agreement between sources with different owners counts for more, and the report
marks descriptions that rest on a single source. The trade-off is that a book can appear with thin evidence, but she always sees that it is thin.</p>
<h3>Evaluate the ranking in shadow mode before it touches the report</h3>
<p>The fit model scores each book against a rubric of her preferences. It ran silently beside the old ordering
for 14 production runs and was compared with the decisions she actually made. Within-run AUC rose from 0.61 to 0.75
and Recall@40% by 22 points, and only then did it start ordering her review list.
<a href="{auto['links']['scoring_post']}">How the scoring works</a>.</p>
<h3>Read-only access to the publisher's system, enforced in code</h3>
<p>To measure real outcomes, the nightly run reads the publisher's rights and catalog system, about 16,000 rights requests,
over a WireGuard tunnel that is opened on demand. The client can only read. That limit is in the code, not in a policy document.</p>
<h3>Move to a server in two steps</h3>
<p>While the workflow was changing every week I kept it on my own machine, where it was easy to debug, and moved only the search adapter
behind a private network so its key lived in one place. Once the run was stable, the whole thing moved to a small home server with a nightly timer.
I no longer start anything by hand, and the editor can ask her agent for an extra run.</p>
<h3>Mark a Russian edition, never hide the book</h3>
<p>An earlier automated check for existing Russian editions was not reliable, so I removed it. The current one searches again,
and when it finds an edition it puts a mark on the card with the evidence. It never removes a book, because a wrong match would hide a title she might want.</p>
<h3>Fail closed on outside data</h3>
<p>The Amazon Best Sellers tracker keeps a time series in SQLite and matches books by print ISBN.
If a match is uncertain, the card shows nothing rather than a guess.</p>
<p>Three of the decision records are worth reading in full:</p>
<ul>
<li><a href="https://github.com/chillyweather/as-snapshot/blob/main/docs/adr/0006-agent-extraction-default-collector.md">Why agents read the sources instead of custom parsers</a></li>
<li><a href="https://github.com/chillyweather/as-snapshot/blob/main/docs/adr/0022-the-scan-runs-every-night.md">Why it runs every night</a></li>
<li><a href="https://github.com/chillyweather/as-snapshot/blob/main/docs/adr/0024-russian-edition-finding-is-a-mark.md">Why a Russian edition is marked, not hidden</a></li>
</ul>

<h2 id="operations">Running it every night</h2>
<h3>Cost and time</h3>
<p>A typical night takes about 49 minutes, and its model calls cost about $0.67 at list price. Across 17 runs from 27 November to 12 December 2026,
the cost ranged from $0.62 to $1.23. That doesn't include web searches, paid sources or the server.</p>
<h3>Choosing the model</h3>
<p>I tested DeepSeek V4.1 Flash and Claude Haiku 5.5 on the same 27 saved sources. Each gave 73 valid results out of 81.
I estimated Haiku at $3.50–4 a night for reading the sources alone, so I chose DeepSeek. The model is set in a config file, so I can switch without rewriting the pipeline.</p>
<h3>When something fails</h3>
<p>One broken source doesn't stop the night. A failed extraction can be retried once, and a book is dropped if its evidence link isn't on the source page.
If the 1:00 run doesn't finish, a second attempt starts at 3:00. If new code fails its checks, the server can run the last version that passed,
as long as the data and settings are still compatible. I get a report each morning.</p>
<h3>What the models see</h3>
<p>The nightly models get public source pages, book details and some trade news I have permission to use. They don't get the editor's notes, her decisions
or the publisher's rights requests. A separate tool, which I run by hand, sends her notes and verdicts to a model to group her recurring reasons.
It doesn't attach the title or author.</p>

<h2 id="results">Results</h2>
<p>Since July 2026, 44 of the editor's 209 foreign rights requests, about one in five, were for books AutoScout had surfaced to her first.
The figure comes from the publisher's rights database and is matched by title and date, so it is an estimate. I do not claim any deal from it.</p>
<blockquote>"The biggest change is that all the sources are now in one place, which gives me a much wider range of books to choose from.
I can review them much faster, with descriptions and links to the original sources right there, instead of constantly switching between dozens of tabs."
<footer>{e(partner['name'])}</footer></blockquote>

<h2 id="changes">What I would change</h2>
<ul>
<li>The 44-of-209 figure is matched by title and date. I would add an explicit "came from AutoScout" mark at the moment she files a request.</li>
<li>It serves one editor on one server. A second user would need a hosted version with separate data for each person.</li>
</ul>

<h2 id="code">Code</h2>
<p>The working repository is private because it holds the editor's notes. A public snapshot with the code and tests is at
<a href="{auto['links']['code']}">github.com/chillyweather/as-snapshot</a>. The earlier, longer write-up is
<a href="{auto['links']['case_study']}">on the blog</a>.</p>
"""
autoscout = case_study(
    auto,
    f"Case study · {auto['dates']} · {auto['status']}",
    "AutoScout",
    "A nightly book scout for an acquisitions editor. AI agents search 40 sources in ten languages and compile a ranked list of nonfiction books with links to the evidence.",
    autoscout_main,
    [
        ("My role", f"{e(auto['role'])}. Discovery with the editor, system design, directing coding agents, and verifying results."),
        ("Built with", f'<a href="{partner["linkedin"]}">{e(partner["name"])}</a>, acquisitions editor (adult nonfiction).'),
        ("Status", e(auto["status"])),
    ],
    facts_html=autoscout_facts,
    toc=[
        ("demo", "Watch the demo"),
        ("problem", "The problem"),
        ("what-it-does", "What it does"),
        ("decisions", "Decisions and trade-offs"),
        ("operations", "Running it every night"),
        ("results", "Results"),
        ("changes", "What I would change"),
        ("code", "Code"),
    ],
    next_proj="tidy-ds-toolbox",
)
page("work/autoscout", "AutoScout case study | Dmitri Dmitriev", autoscout,
     "AutoScout: an agent-operated nightly book scouting system. Problem, decisions, evals and results.", "work/")

# ---------------------------------------------------------------- tidy
tidy = PROJ["tidy-ds-toolbox"]
toolbox_docs = urljoin(tidy["links"]["documentation"], "/")
toolbox_code = tidy["links"]["code"]
tidy_main = f"""
<h2 id="problem">Reviewing a button</h2>
<p>A button looks fine with “Save” on it. What happens when the label becomes “Save and continue” and the button has to fit a narrower space?</p>
<p>At Kido, that question was part of just one item on our 19-point component checklist. Designers also had to check every variant, verify colors across themes and keep the documentation up to date.</p>
<p>I worked with the designers to figure out which checks the plugin could run for them and which decisions they wanted to keep.</p>

<h2 id="built">Testing the layout in Figma</h2>
<p><a href="{toolbox_docs}modules/tidy-qa/">Tidy QA</a> automates all or part of <strong>16 of the 19 checks</strong>. The other three, including checking the design against Storybook, stay on the list for a person to review. Designers can put the results beside the component in Figma and see which layer caused each finding.</p>
<p>Back to the button. Figma tells me how wide it is now. To find out what happens at a different width, I have to try it.</p>
<p>I built a <a href="{toolbox_code}/blob/main/src/plugins/qa/resize-probe.ts">resize check</a> that creates a temporary instance off the canvas, changes its width, gives it longer text and measures where the layers end up. It removes the instance afterwards. The original component stays untouched.</p>
<p>If the frame clips the label, the check reports a defect. If two layers start to overlap, it shows the designer the measurements. A stack of avatars, for example, might overlap on purpose.</p>

<h2 id="decision">Where Claude fits</h2>
<p>I built a local <a href="{toolbox_docs}setup/how-it-connects/">MCP server and Figma bridge</a> so Claude Code could call specific operations in the open file. Each operation has typed inputs and a test of its own.</p>
<p>One of the modules, <a href="{toolbox_docs}modules/tidy-doc/">Tidy Doc</a>, builds a documentation page from a component. A designer can run it from the panel for a page of variants, examples and measurements, or ask Claude to draft the usage guidance too.</p>
<p>A model could tell me the button was 48 pixels tall. That would pass a type check even if the button was 40 pixels tall. So I <a href="{toolbox_code}/blob/main/docs/adr/0008-facts-re-resolved-at-build.md">kept measurements out of Claude’s draft</a>. The plugin reads them from Figma when it builds the page. If the draft refers to a variant someone has since deleted, the build stops and identifies the missing variant.</p>

<h2 id="audit">From notes to a client report</h2>
<p>For a design audit, the reviewer decides what needs fixing and how serious it is. The repetitive part comes afterwards, when every finding needs a screenshot, an explanation and a link back to the design.</p>
<p>With <a href="{toolbox_docs}modules/audit/">Audit</a>, the reviewer writes each note once, beside the relevant layer. The plugin collects the notes across the file and builds a report with screenshots and links. The team can export a PDF for the client or a CSV for a tracker.</p>

<h2 id="change">What I’d measure earlier</h2>
<p>I added a Node.js and PostgreSQL analytics service late in the project. It could tell me how often someone ran a tool. The question I wanted to answer was how much work it saved them.</p>
<p>Next time I’d start by timing a manual component review and recording the issues the designer found. That would give me two things to compare after shipping the first checks. Did the review get faster? Did we still catch the same problems?</p>
"""
tidy_html = case_study(
    tidy,
    "Case study · Kido",
    "Tidy DS Toolbox",
    "My largest project at Kido was a Figma plugin that brought 12 tools into one place. Designers used it daily to review components, document them and report issues to clients.",
    tidy_main,
    [
        ("My role", "I joined Kido as a UI/UX designer and moved into full-stack development. I owned the Toolbox architecture, backend and releases, working with a UI engineer."),
        ("Status", e(tidy["status"])),
    ],
    toc=[
        ("problem", "Reviewing a button"),
        ("built", "Testing the layout in Figma"),
        ("decision", "Where Claude fits"),
        ("audit", "From notes to a client report"),
        ("change", "What I’d measure earlier"),
    ],
    next_proj="editorial-memory",
)
page("work/tidy-ds-toolbox", "Tidy DS Toolbox case study | Dmitri Dmitriev", tidy_html,
     "How I built a Figma plugin at Kido to test component layouts, generate documentation from live designs and turn audit notes into client reports.", "work/")

# ---------------------------------------------------------------- editorial memory
em = PROJ["editorial-memory"]
em_main = """
<h2 id="why">Why</h2>
<p>AutoScout stores every decision the editor makes. A new book is easier to judge next to the similar ones she already accepted or rejected, with her reasons.</p>
<h2 id="approach">Approach</h2>
<ul>
<li><b>Benchmark first.</b> A frozen set of questions with known relevant records, scored with recall@5 and MRR, exists before any retrieval is tuned.</li>
<li><b>Written by hand.</b> I type the core code myself with LangChain, so I can defend every line of it. LangSmith evaluation and LangGraph orchestration are next.</li>
<li><b>Private data stays private.</b> The editor's notes never go into the public repository. Public examples are invented.</li>
</ul>
<h2 id="status">Status</h2>
<p>The metrics, the benchmark harness and their tests are written. Results will be published here with the numbers when the comparison of retrieval methods is done.</p>
"""
em_html = case_study(
    em,
    f"In progress · {em['dates']}",
    "Editorial Memory",
    'A RAG component for AutoScout that answers "have we seen something like this, and what did she decide?"',
    em_main,
    [
        ("My role", e(em["role"])),
        ("Status", e(em["status"])),
    ],
    toc=[
        ("why", "Why"),
        ("approach", "Approach"),
        ("status", "Status"),
    ],
    next_proj="builder-kit",
)
page("work/editorial-memory", "Editorial Memory | Dmitri Dmitriev", em_html,
     "Editorial Memory: a benchmark-first RAG build for AutoScout with LangChain.", "work/")

# ---------------------------------------------------------------- builder kit
bk = PROJ["builder-kit"]
bk_main = """
<h2 id="what">What it is</h2>
<p>Six tools behind one MCP endpoint over Streamable HTTP: list and fetch app templates from R2, register, list and delete apps in D1, and a feature flag in KV.
I built it in two days to learn the Cloudflare platform properly, and I use it from Claude Code.</p>
<h2 id="decisions">Decisions</h2>
<ul>
<li><b>Sign-in through Cloudflare Access with OAuth and PKCE,</b> and the Worker verifies the Access JWT itself instead of trusting the edge.</li>
<li><b>Every query is scoped to its owner.</b> A test tries to delete another user's app and must fail.</li>
<li><b>Zod schemas on every tool input.</b></li>
<li><b>18 integration tests run in the Workers runtime,</b> and GitHub Actions type-checks, lints, tests and deploys on merge, including D1 migrations with a scoped API token.</li>
</ul>
<h2 id="production">What I would add before calling it production</h2>
<p>An audit log, rate limiting with Durable Objects in place of the simple KV counter, a staging environment and alerts.</p>
"""
bk_html = case_study(
    bk,
    f"Learning project · {bk['dates']} · {bk['status']}",
    "Builder Kit",
    bk["one_line"],
    bk_main,
    [
        ("My role", e(bk["role"])),
        ("Status", e(bk["status"])),
    ],
    toc=[
        ("what", "What it is"),
        ("decisions", "Decisions"),
        ("production", "Before production"),
    ],
    next_proj="autoscout",
)
page("work/builder-kit", "Builder Kit | Dmitri Dmitriev", bk_html,
     "Builder Kit with OAuth, per-user isolation and CI/CD.", "work/")

# ---------------------------------------------------------------- how I build
PRINCIPLES = [
    ("Start with the person, not the tool",
     "I watch the work being done and ask where it hurts. AutoScout started from an editor's voice notes, and the Toolbox from sitting beside designers. The first version is the smallest thing that removes one real step."),
    ("Write it down before building",
     "Each piece of work starts as a written issue: what changes, why, and how we will know it worked. Decisions that shape the system go into architecture decision records. AutoScout has 28."),
    ("Decide what must be deterministic",
     "A model writes descriptions and scores fit. Code does everything that has to be right every time: schema validation of model output, re-fetching cited pages, matching by ISBN, importing decisions. When a check cannot be sure, it fails closed and shows nothing."),
    ("Prove it offline",
     "AutoScout has more than 16,000 tests that run without network access, plus a check that two runs on the same fixtures produce identical output. That is what lets agents change the code quickly without breaking the nightly run."),
    ("Measure model changes before they go live",
     "A new model or prompt runs in shadow mode beside the current one and is compared against real decisions. The fit model went live only after 14 runs showed AUC moving from 0.61 to 0.75."),
    ("Two agents, one human",
     "One agent takes an issue, works in an isolated directory, runs the checks and opens a pull request. A different agent reviews it independently. Agreed findings are fixed and reviewed again. Clean pull requests merge on their own, and unresolved findings and product decisions come back to me."),
    ("Keep the user in charge",
     "The editor makes every editorial choice. The system shows its evidence, marks what is weak and records what she decided."),
]

principle_rows = "".join(
    f'<div class="principle">'
    f'<div class="principle-head"><span class="principle-num">{i:02d}</span><h2>{e(title)}</h2></div>'
    f'<div class="principle-body"><p>{e(body)}</p></div>'
    f'</div>'
    for i, (title, body) in enumerate(PRINCIPLES, 1)
)

how = f"""
<div class="page-head">
<p class="eyebrow">Methodology</p>
<h1>How I build</h1>
<p class="lede">Coding agents write most of my code. These are the rules that make the result dependable.</p>
</div>
<div class="principles">
{principle_rows}
</div>
<div class="callout-bar">
<p>Want to see these seven rules running in production?</p>
<a class="btn primary" href="../work/autoscout/">Read the AutoScout case study →</a>
</div>
"""
page("how-i-build", "How I build | Dmitri Dmitriev", how,
     "How Dmitri Dmitriev builds with coding agents: specs, deterministic checks, offline tests, shadow-mode evals and review.", "how-i-build/")

# ---------------------------------------------------------------- hire
langs = ", ".join(f"{k} ({v})" for k, v in P["languages"].items())
blurb = ("Dmitri Dmitriev is a product engineer in Ramat Gan who builds AI agent workflows and internal tools. "
         "His book scouting system AutoScout runs nightly for an acquisitions editor: 44 of her 209 rights requests since July 2026 "
         "were for books it surfaced first. Before that he built internal tools and Figma plugins at Kido for clients such as Palo Alto Networks. "
         "TypeScript, Node.js, Python. Portfolio: dmdz.dev")
hire = f"""
<div class="page-head hire-head">
<div id="contact">
<p class="available"><span class="status-dot"></span>Available for work</p>
<h1>Let’s work together.</h1>
<p class="lede">I’m looking for a product engineering role in AI and automation. <span>Email me at <a href="mailto:{L['email']}">{e(L['email'])}</a>.</span></p>
<div class="cta">
<a class="btn primary" href="{L['cv']}" download="Dmitri-Dmitriev-CV.pdf">Download CV <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg></a>
<a class="social" aria-label="LinkedIn" href="{L['linkedin']}">{LINKEDIN} LinkedIn</a>
<a class="social" aria-label="GitHub" href="{L['github']}">{GITHUB} GitHub</a>
</div>
</div>
<blockquote class="recommendation">
<p>“What sets Dima apart is how closely he works with the people who use his tools.”</p>
<footer><strong>Ido Zaifman</strong>Co-Founder &amp; Co-CEO, Kido</footer>
</blockquote>
</div>
<div class="hire-layout">
<div>
<dl class="kv">
<dt>Looking for</dt><dd>{e(', '.join(P['target_roles']))}</dd>
<dt>Location</dt><dd>{e(P['location'])}. {e(', '.join(P['work_modes']))}.</dd>
<dt>Languages</dt><dd>{e(langs)}</dd>
<dt>Core stack</dt><dd>TypeScript, Node.js, Python, React, PostgreSQL, MCP servers, LLM workflows and evals, Docker, CI/CD</dd>

</dl>

<h2>Proof in three links</h2>
<div class="proof-links">
<a class="proof-link" href="../work/autoscout/">
<div><b>AutoScout case study</b><span>44 of 209 rights requests were for books the editor first saw in AutoScout.</span></div>
<span class="arrow">→</span>
</a>
<a class="proof-link" href="{auto['links']['code']}">
<div><b>AutoScout code snapshot</b><span>The code, the offline tests and the architecture decision records.</span></div>
<span class="arrow">↗</span>
</a>
<a class="proof-link" href="../work/tidy-ds-toolbox/">
<div><b>Tidy DS Toolbox</b><span>One Figma plugin with 12 tools that Kido’s designers used daily.</span></div>
<span class="arrow">→</span>
</a>
</div>
</div>

<aside class="hire-aside">
<div class="panel">
<h2>Referring me to someone?</h2>
<p>Here’s a short introduction you can use.</p>
<div class="copybox" id="referral-blurb">{e(blurb)}</div>
<button type="button" class="btn" id="copy-blurb" aria-live="polite" hidden>Copy introduction</button>
</div>
</aside>
</div>
<script>
(function(){{
  var btn = document.getElementById('copy-blurb');
  var box = document.getElementById('referral-blurb');
  if (!btn || !box || !navigator.clipboard) return;
  btn.hidden = false;
  btn.addEventListener('click', async function(){{
    try {{
      await navigator.clipboard.writeText(box.textContent.trim());
      btn.textContent = 'Copied';
    }} catch {{
      window.getSelection().selectAllChildren(box);
      btn.textContent = 'Text selected. Copy manually.';
    }}
    setTimeout(function(){{ btn.textContent = 'Copy introduction'; }}, 3000);
  }});
}})();
</script>
"""
page("hire", "Hire me | Dmitri Dmitriev", hire,
     "Target roles, location, stack, proof links and contact for Dmitri Dmitriev, product engineer.", "hire/")

for asset in ("style.css", "favicon.svg"):
    shutil.copy(HERE / asset, OUT / asset)
shutil.copytree(HERE / "assets", OUT / "assets", dirs_exist_ok=True)
public = json.loads(json.dumps({k: v for k, v in DATA.items() if k != "_about"}))
for _p in public["projects"]:
    for _r in _p.get("results", []):
        _r.pop("caveat", None)
(OUT / "portfolio.json").write_text(json.dumps(public, indent=2, ensure_ascii=False))
print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))
(OUT / "CNAME").write_text("dmdz.dev\n")
(OUT / ".nojekyll").write_text("")
