#!/usr/bin/env python3
"""Build the portfolio site from ../portfolio.json.

Usage: python3 build.py [output_dir]   (default: ../docs, which GitHub Pages serves)
No dependencies. Facts (numbers, links, roles) come from portfolio.json;
the longer prose for each page lives in this file.
"""
import html
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE.parent / "portfolio.json").read_text())
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "docs"
P = DATA["person"]
PROJ = {p["id"]: p for p in DATA["projects"]}
L = P["links"]
e = html.escape

NAV = [("Work", "work/"), ("How I build", "how-i-build/"), ("Writing", L["blog"]), ("Hire me", "hire/")]


def page(path, title, body, desc, current="", full=False):
    depth = len(path.split("/")) if path else 0
    root = "../" * depth
    nav = []
    for label, href in NAV:
        url = href if href.startswith("http") else root + href
        cur = ' aria-current="page"' if href == current else ""
        cls = ' class="nav-cta"' if href == "hire/" else ""
        nav.append(f'<a href="{url}"{cur}{cls}>{label}</a>')
    if not full:
        body = f'<div class="wrap"><div class="page-shell">{body}</div></div>'
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..600&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="icon" type="image/svg+xml" href="{root}favicon.svg">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header class="site"><div class="wrap mast">
<a class="wordmark" href="{root or './'}">Dmitri Dmitriev</a>
<nav aria-label="Main">{''.join(nav)}</nav>
</div></header>
<main>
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


def roles():
    return '<ul class="roles">' + "".join(f"<li>{e(r)}</li>" for r in P["target_roles"]) + "</ul>"


def tags(items):
    if not items:
        return ""
    return '<ul class="tags">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def links_row(p):
    names = {"code": "Code", "architecture": "Architecture", "case_study": "Case study",
             "scoring_post": "Scoring write-up", "article": "Article", "video": "Video"}
    out = [f'<a href="{u}">{names[k]} ↗</a>' for k, u in p.get("links", {}).items() if u and k in names]
    return '<div class="meta-row">' + "".join(out) + "</div>" if out else ""


def feature_autoscout(root, blurb):
    p = PROJ["autoscout"]
    return f"""<a class="feature-card" href="{root}work/autoscout/">
<div class="feature-main">
<div class="meta">{e(p.get("status", p["dates"]))}</div>
<h3>{e(p["name"])}</h3>
<p>{blurb}</p>
{tags(p.get("stack", [])[:5])}
<span class="more">Read the case study →</span>
</div>
<div class="feature-metrics" aria-label="Key metrics">
<div><b>44 / 209</b><span>rights requests surfaced first</span></div>
<div><b>0.61 → 0.75</b><span>ranking AUC in shadow eval</span></div>
<div><b>40 sources</b><span>in 10 languages, nightly</span></div>
<div><b>16,000+</b><span>offline tests &amp; 28 ADRs</span></div>
</div>
</a>"""


def card(pid, root, blurb):
    p = PROJ[pid]
    return (f'<a class="card" href="{root}work/{pid}/">'
            f'<div class="meta">{e(p.get("status", p["dates"]))}</div>'
            f'<h3>{e(p["name"])}</h3>'
            f'<p>{blurb}</p>'
            f'{tags(p.get("stack", [])[:4])}'
            f'<span class="more">Read the case study →</span></a>')


def case_study(p, eyebrow, title, lede, main_html, kv_items, facts_html="", toc=None, next_proj=None):
    kv_rows = "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>" for k, v in kv_items)
    stack_html = f'<dt>Stack</dt><dd>{tags(p.get("stack", []))}</dd>' if p.get("stack") else ""
    toc_box = ""
    if toc:
        items = "".join(f'<li><a href="#{anchor}">{e(label)}</a></li>' for anchor, label in toc)
        toc_box = f'<div class="aside-box"><h3>On this page</h3><ul class="toc">{items}</ul></div>'
    next_link = ""
    if next_proj:
        np = PROJ[next_proj]
        next_link = f'<a href="../{next_proj}/">Next: {e(np["name"])} →</a>'
    return f"""
<div class="page-head">
<a class="crumb" href="../">← All work</a>
<p class="eyebrow">{e(eyebrow)}</p>
<h1>{e(title)}</h1>
<p class="lede">{e(lede)}</p>
{links_row(p)}
</div>
{facts_html}
<div class="case-layout">
<article class="case-main prose">
{main_html}
</article>
<aside class="case-aside">
<div class="aside-box">
<h3>Project details</h3>
<dl class="aside-kv">
{kv_rows}
{stack_html}
</dl>
</div>
{toc_box}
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
<div>
<p class="eyebrow">Product Engineer · AI Agents &amp; Workflow Automation</p>
<h1>AI agent workflows and internal tools that people use every working day.</h1>
<p class="lede">I work with the person doing the job, find where the process breaks, and ship a tool they can depend on.</p>
<div class="cta">
<a class="btn primary" href="hire/">Hiring? Start here</a>
<a class="btn" href="work/autoscout/">See the AutoScout case study</a>
</div>
</div>
<aside class="proof" aria-label="Headline result">
<div class="proof-label">Production outcome</div>
<div class="big">44<small>of 209</small></div>
<p>foreign rights requests an editor filed since July 2026 were for books my system showed her first.</p>
<div class="src"><span>AutoScout · nightly since May 2026</span><a href="work/autoscout/">How it works →</a></div>
</aside>
</div>
</div>

<div class="band"><div class="wrap"><div class="stats">
<div><b>Nightly</b><span>AutoScout runs in production for a working acquisitions editor</span></div>
<div><b>0.61 → 0.75</b><span>ranking AUC, measured in shadow mode before the model went live</span></div>
<div><b>16,000+</b><span>offline tests that keep agent-written code safe to ship</span></div>
<div><b>12</b><span>Figma tools a design studio used daily, built at Kido</span></div>
</div></div></div>

<section><div class="wrap">
<div class="section-head"><h2>Selected work</h2><a href="work/">All work →</a></div>
{feature_autoscout('', 'A book scouting system built with an acquisitions editor. It scans 40 sources in ten languages every night, writes a sourced description for each book and orders the list with an evaluated fit model.')}
<div class="grid">
{card('tidy-ds-toolbox', '', 'Internal tools for a design-system studio, client plugins for Palo Alto Networks, and an MCP server so coding agents could work on design files within limits.')}
{card('builder-kit', '', 'A remote MCP server on Cloudflare Workers with OAuth sign-in, per-user isolation and CI/CD.')}
</div>
</div></section>

<section class="tight"><div class="wrap">
<div class="section-head"><h2>How I work</h2><a href="how-i-build/">The full method →</a></div>
<div class="steps">
<div><h3>Start with the person</h3><p>I watch the work being done and ask where it hurts. The first version removes one real step.</p></div>
<div><h3>Make it dependable</h3><p>Schema validation and evidence checks around every model call, with offline tests behind them.</p></div>
<div><h3>Measure before shipping</h3><p>New models run in shadow mode against real decisions and go live only when the numbers hold.</p></div>
</div>
</div></section>

<section><div class="wrap">
<div class="closing">
<div>
<h2>Looking for a product engineer who ships AI workflows?</h2>
{roles()}
</div>
<div class="cta"><a class="btn primary" href="hire/">Start here</a><a class="btn" href="{L['linkedin']}">LinkedIn</a></div>
</div>
</div></section>
"""
page("", "Dmitri Dmitriev, Product Engineer", home,
     "Product engineer in Israel building AI agent workflows, internal tools and integrations. Case studies with code, evals and results.", full=True)

# ---------------------------------------------------------------- work index
sm = PROJ["site-mapper"]
fg = PROJ["field-guide"]
work = f"""
<div class="page-head">
<p class="eyebrow">Portfolio</p>
<h1>Work</h1>
<p class="lede">Four projects, each with its code, its decisions and what I would change.</p>
</div>
{feature_autoscout('../', e(auto['one_line']))}
<div class="grid three">
{card('tidy-ds-toolbox', '../', e(PROJ['tidy-ds-toolbox']['one_line']))}
{card('editorial-memory', '../', e(PROJ['editorial-memory']['one_line']))}
{card('builder-kit', '../', e(PROJ['builder-kit']['one_line']))}
</div>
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
<div><b>16,000+</b><span>offline tests and 28 recorded architecture decisions</span></div>
</div>
"""
autoscout_main = f"""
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
    "AutoScout: a nightly book scout for an acquisitions editor",
    "An agent-operated system that finds promising nonfiction across markets and gives one editor a single report to review, with evidence for every book.",
    autoscout_main,
    [
        ("My role", f"{e(auto['role'])}. Discovery with the editor, system design, directing coding agents, and verifying results."),
        ("Built with", f'<a href="{partner["linkedin"]}">{e(partner["name"])}</a>, acquisitions editor (adult nonfiction).'),
        ("Status", e(auto["status"])),
    ],
    facts_html=autoscout_facts,
    toc=[
        ("problem", "The problem"),
        ("what-it-does", "What it does"),
        ("decisions", "Decisions and trade-offs"),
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
tidy_main = f"""
<h2 id="problem">The problem</h2>
<p>Design-system work is full of repeated manual steps: documenting components, tagging spacing, writing release notes, auditing files.
Each one is small, and together they took the designers hours a week.</p>
<h2 id="built">What I built</h2>
<ul>
<li><b>The Toolbox.</b> Twelve modules in one plugin, each fixing one manual step I had watched a designer do.</li>
<li><b>A release-notes plugin for Palo Alto Networks.</b> I worked through the release process with the client's design-system lead first. The plugin was still in use in spring 2026.</li>
<li><b>An MCP server and Figma bridge.</b> Twelve typed, individually tested operations that let coding agents read and change design files, with timeouts, response-size limits and network restrictions.</li>
<li><b>An analytics service.</b> Node.js and Express on PostgreSQL, with event validation, access controls, migrations and SQL views, built to measure which modules were really used.</li>
</ul>
<h2 id="decision">A decision I am glad about</h2>
<p>Tidy Guide began as a full documentation platform: Figma plugins, a React viewer and an Express and MongoDB backend that I owned.
Watching how it was used showed that people needed a small part of it. I cut it down to a Lite version, and that is the one the studio adopted.
The full story is in <a href="{tidy['links']['case_study']}">The plugin that could have been</a>.</p>
<h2 id="change">What I would change</h2>
<p>I built the analytics service late. Had it shipped with the first modules, the decision to simplify Tidy Guide would have come months earlier and with numbers behind it.</p>
"""
tidy_html = case_study(
    tidy,
    f"Case study · Kido · {tidy['dates']}",
    "Tidy DS Toolbox: internal tools for a design-system studio",
    "A TypeScript and React suite of 12 Figma modules that the studio's designers used every day.",
    tidy_main,
    [
        ("My role", "Full-stack developer at Kido (Matter Design Ltd.). Joined as UI/UX designer, moved into engineering; owned architecture, backend and releases alongside a UI engineer."),
        ("Clients", e(", ".join(tidy["clients"]))),
        ("Status", e(tidy["status"])),
    ],
    toc=[
        ("problem", "The problem"),
        ("built", "What I built"),
        ("decision", "A decision I am glad about"),
        ("change", "What I would change"),
    ],
    next_proj="editorial-memory",
)
page("work/tidy-ds-toolbox", "Tidy DS Toolbox case study | Dmitri Dmitriev", tidy_html,
     "Tidy DS Toolbox: 12 Figma tools, an MCP server and client plugins built at Kido.", "work/")

# ---------------------------------------------------------------- editorial memory
em = PROJ["editorial-memory"]
em_main = """
<h2 id="why">Why</h2>
<p>AutoScout stores every decision the editor makes. A new book is easier to judge next to the similar ones she already accepted or rejected, with her reasons.</p>
<h2 id="approach">Approach</h2>
<ul>
<li><b>Benchmark first.</b> A frozen set of questions with known relevant records, scored with recall@5 and MRR, exists before any retrieval is tuned.</li>
<li><b>Written by hand.</b> I type the core code myself with LangChain, LangGraph and LangSmith, so I can defend every line of it.</li>
<li><b>Private data stays private.</b> The editor's notes never go into the public repository. Public examples are invented.</li>
</ul>
<h2 id="status">Status</h2>
<p>The metrics, the benchmark harness and their tests are written. Results will be published here with the numbers when the comparison of retrieval methods is done.</p>
"""
em_html = case_study(
    em,
    f"In progress · {em['dates']}",
    "Editorial memory: retrieval over an editor's past decisions",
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
page("work/editorial-memory", "Editorial memory | Dmitri Dmitriev", em_html,
     "Editorial memory: a benchmark-first RAG build for AutoScout with LangChain, LangGraph and LangSmith.", "work/")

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
<li><b>19 integration tests run in the Workers runtime,</b> and GitHub Actions type-checks, lints, tests and deploys on merge, including D1 migrations with a scoped API token.</li>
</ul>
<h2 id="production">What I would add before calling it production</h2>
<p>An audit log, rate limiting with Durable Objects in place of the simple KV counter, a staging environment and alerts.</p>
"""
bk_html = case_study(
    bk,
    f"Learning project · {bk['dates']} · {bk['status']}",
    "Builder Kit: a remote MCP server on Cloudflare Workers",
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
     "Builder Kit: a remote MCP server on Cloudflare Workers with OAuth, per-user isolation and CI/CD.", "work/")

# ---------------------------------------------------------------- how I build
PRINCIPLES = [
    ("Start with the person, not the tool",
     "I watch the work being done and ask where it hurts. AutoScout started from an editor's voice notes, and the Toolbox from sitting beside designers. The first version is the smallest thing that removes one real step."),
    ("Write it down before building",
     "Each piece of work starts as a written issue: what changes, why, and how we will know it worked. Decisions that shape the system go into architecture decision records. AutoScout has 21."),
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
<div class="page-head">
<p class="eyebrow">Availability &amp; brief</p>
<h1>For recruiters and hiring managers</h1>
<p class="lede">Everything you need in one minute.</p>
</div>
<div class="hire-layout">
<div>
<dl class="kv">
<dt>Looking for</dt><dd>{e(', '.join(P['target_roles']))}</dd>
<dt>Location</dt><dd>{e(P['location'])}. {e(', '.join(P['work_modes']))}.</dd>
<dt>Languages</dt><dd>{e(langs)}</dd>
<dt>Core stack</dt><dd>TypeScript, Node.js, Python, React, PostgreSQL, MCP servers, LLM workflows and evals, Docker, CI/CD</dd>
<dt>Available</dt><dd><span class="status-dot" aria-hidden="true"></span>Now</dd>
</dl>

<h2>Proof in three links</h2>
<div class="proof-links">
<a class="proof-link" href="../work/autoscout/">
<div><b>AutoScout case study</b><span>A system in nightly production with a real user and measured results.</span></div>
<span class="arrow">→</span>
</a>
<a class="proof-link" href="{auto['links']['code']}">
<div><b>AutoScout code snapshot</b><span>The code, the offline tests and the architecture decision records.</span></div>
<span class="arrow">↗</span>
</a>
<a class="proof-link" href="../work/tidy-ds-toolbox/">
<div><b>Tidy DS Toolbox</b><span>Internal tools and enterprise client delivery at Kido.</span></div>
<span class="arrow">→</span>
</a>
</div>
</div>

<aside class="hire-aside">
<div class="panel" id="contact">
<h2>Contact</h2>
<p>The fastest way is a message on <a href="{L['linkedin']}">LinkedIn</a> (linkedin.com/in/dmitridmitriev). My CV is available on request.</p>
<div class="cta">
<a class="btn primary" href="{L['linkedin']}">Message on LinkedIn</a>
<a class="btn" href="{L['github']}">GitHub</a>
</div>
</div>

<div class="panel">
<h2>Referring me to someone?</h2>
<p>Ready-to-paste intro:</p>
<div class="copybox" id="referral-blurb">{e(blurb)}</div>
<button type="button" class="btn" id="copy-blurb">Copy blurb</button>
</div>
</aside>
</div>
<script>
(function(){{
  var btn = document.getElementById('copy-blurb');
  var box = document.getElementById('referral-blurb');
  if (!btn || !box || !navigator.clipboard) return;
  btn.addEventListener('click', function(){{
    navigator.clipboard.writeText(box.textContent.trim()).then(function(){{
      btn.textContent = 'Copied';
      setTimeout(function(){{ btn.textContent = 'Copy blurb'; }}, 2000);
    }});
  }});
}})();
</script>
"""
page("hire", "Hire me | Dmitri Dmitriev", hire,
     "Target roles, location, stack, proof links and contact for Dmitri Dmitriev, product engineer.", "hire/")

for asset in ("style.css", "favicon.svg"):
    shutil.copy(HERE / asset, OUT / asset)
public = json.loads(json.dumps({k: v for k, v in DATA.items() if k != "_about"}))
for _p in public["projects"]:
    for _r in _p.get("results", []):
        _r.pop("caveat", None)
(OUT / "portfolio.json").write_text(json.dumps(public, indent=2, ensure_ascii=False))
print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))
(OUT / "CNAME").write_text("dmdz.dev\n")
(OUT / ".nojekyll").write_text("")
