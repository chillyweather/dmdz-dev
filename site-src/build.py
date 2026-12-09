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
        body = f'<div class="wrap"><div class="page">{body}</div></div>'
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
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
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


def links_row(p, root):
    names = {"code": "Code", "architecture": "Architecture", "case_study": "Case study",
             "scoring_post": "Scoring write-up", "article": "Article", "video": "Video"}
    out = [f'<a href="{u}">{names[k]}</a>' for k, u in p.get("links", {}).items() if u and k in names]
    return '<div class="meta-row">' + "".join(out) + "</div>"


def card(pid, root, blurb, feature=False):
    p = PROJ[pid]
    cls = "card feature" if feature else "card"
    return (f'<a class="{cls}" href="{root}work/{pid}/"><div class="meta">{e(p.get("status", p["dates"]))}</div>'
            f'<h3>{e(p["name"])}</h3><p>{blurb}</p><span class="more">Read the case study →</span></a>')


# ---------------------------------------------------------------- home
auto = PROJ["autoscout"]
home = f"""
<div class="wrap">
<div class="hero">
<div>
<p class="eyebrow">Product Engineer · AI Agents & Workflow Automation</p>
<h1>AI agent workflows and internal tools that people use every working day.</h1>
<p class="lede" style="margin-top:1.5rem">I work with the person doing the job, find where the process breaks, and ship a tool they can depend on.</p>
<div class="cta">
<a class="btn primary" href="hire/">Hiring? Start here</a>
<a class="btn" href="work/autoscout/">See the AutoScout case study</a>
</div>
</div>
<aside class="proof" aria-label="Headline result">
<div class="big">44<small>of 209</small></div>
<p>foreign rights requests an editor filed since July 2026 were for books my system showed her first.</p>
<div class="src">AutoScout, in nightly production since May 2026. <a href="work/autoscout/">How it works</a></div>
</aside>
</div>
</div>

<div class="band"><div class="wrap"><div class="stats">
<div><b>Nightly</b><span>AutoScout runs in production for a working acquisitions editor</span></div>
<div><b>0.61 → 0.75</b><span>ranking AUC, measured in shadow mode before the model went live</span></div>
<div><b>~14,600</b><span>offline tests that keep agent-written code safe to ship</span></div>
<div><b>12</b><span>Figma tools a design studio used daily, built at Kido</span></div>
</div></div></div>

<section><div class="wrap">
<div class="section-head"><h2>Selected work</h2><a href="work/">All work →</a></div>
<div class="grid">
{card('autoscout', '', 'A book scouting system built with an acquisitions editor. It scans 35 sources in nine languages every night, writes a sourced description for each book and orders the list with an evaluated fit model.', feature=True)}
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
<div><h2>Looking for a product engineer who ships AI workflows?</h2>
{roles()}</div>
<div class="cta"><a class="btn primary" href="hire/">Start here</a><a class="btn" href="{L['linkedin']}">LinkedIn</a></div>
</div>
</div></section>
"""
page("", "Dmitri Dmitriev, Product Engineer", home,
     "Product engineer in Israel building AI agent workflows, internal tools and integrations. Case studies with code, evals and results.", full=True)

# ---------------------------------------------------------------- work index
work = f"""
<div class="page-head"><h1>Work</h1>
<p class="lede">Four projects, each with its code, its decisions and what I would change.</p></div>
<div class="grid" style="margin:2rem 0 3rem">
{card('autoscout', '../', e(auto['one_line']), feature=True)}
{card('tidy-ds-toolbox', '../', e(PROJ['tidy-ds-toolbox']['one_line']))}
{card('editorial-memory', '../', e(PROJ['editorial-memory']['one_line']))}
{card('builder-kit', '../', e(PROJ['builder-kit']['one_line']))}
</div>
<div class="prose">
<h2>Smaller projects</h2>
<p><a href="{PROJ['site-mapper']['links']['code']}">Site Mapper</a>: {e(PROJ['site-mapper']['one_line'])}</p>
<p><a href="{PROJ['field-guide']['links']['article']}">Field Guide</a>: {e(PROJ['field-guide']['one_line'])}</p>
</div>
"""
page("work", "Work | Dmitri Dmitriev", work, "Case studies: AutoScout, Tidy DS Toolbox, editorial memory and Builder Kit.", "work/")

# ---------------------------------------------------------------- autoscout
partner = auto["partner"]
autoscout = f"""
<p class="eyebrow">Case study · {e(auto['dates'])} · {e(auto['status'])}</p>
<h1>AutoScout: a nightly book scout for an acquisitions editor</h1>
<p class="lede">An agent-operated system that finds promising nonfiction across markets and gives one editor
a single report to review, with evidence for every book.</p>
{links_row(auto, '../../')}
<div class="facts">
<div><b>44 of 209</b><span>of the editor's rights requests since July 2026 were for books AutoScout surfaced first</span></div>
<div><b>0.61 → 0.75</b><span>within-run AUC after the fit model, measured over 14 production runs</span></div>
<div><b>35</b><span>sources in nine languages, scanned every night</span></div>
<div><b>~14,600</b><span>offline tests and 21 recorded architecture decisions</span></div>
</div>
<dl class="kv">
<dt>My role</dt><dd>{e(auto['role'])}. I did the discovery with the editor, designed the system, directed the coding agents and checked the results.</dd>
<dt>Built with</dt><dd><a href="{partner['linkedin']}">{e(partner['name'])}</a>, who acquires adult nonfiction for a publishing house.</dd>
<dt>Stack</dt><dd>Python, LLM workflows with structured output, SQLite, REST, WireGuard. Development with Claude Code and Codex.</dd>
</dl>

<h2>The problem</h2>
<p>Irina's search for books was neither systematic nor regular. Most of it was whatever arrived in her inbox.
When her usual channels dried up she had to look in markets she knew less well, where it is hard to tell a book
that is doing well from one a literary agent is promoting loudly.</p>
<blockquote>"What you used to look through for three hours once a week suddenly turned out to be a sea of information.
And there's the constant FOMO that someone else will find a book you missed just because it never came into your field of view."
<footer>{e(partner['name'])}</footer></blockquote>
<p>She wanted a regular selection she could review in one place.</p>

<h2>What it does</h2>
<p>Every night AutoScout collects books from award lists, bestseller and reader charts, curated media lists,
audiobook rankings and rights announcements. It merges mentions of the same book across markets, applies her
editorial rules, writes a description for each title with its sources attached, orders the list by likely fit
and produces a report. It remembers her decisions, so a rejected book does not return as a new discovery
unless something meaningful has changed.</p>
<p>The <a href="{auto['links']['architecture']}">architecture site</a> shows how the parts connect.</p>

<h2>Decisions and trade-offs</h2>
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
<h3>Only one part needed a server</h3>
<p>I considered moving the whole workflow to a server. That would have made it harder to debug while it was changing so often.
Only the search adapter had to stay available with its key in one place, so that part moved behind a private network and the rest stayed where I could see it.</p>
<h3>Fail closed on outside data</h3>
<p>The Amazon Best Sellers tracker keeps a time series in SQLite and matches books by print ISBN.
If a match is uncertain, the card shows nothing rather than a guess.</p>

<h2>Results</h2>
<p>Since July 2026, 44 of the editor's 209 foreign rights requests, about one in five, were for books AutoScout had surfaced to her first.
The figure comes from the publisher's rights database and is matched by title and date, so it is an estimate. I do not claim any deal from it.</p>
<blockquote>"The biggest change is that all the sources are now in one place, which gives me a much wider range of books to choose from.
I can review them much faster, with descriptions and links to the original sources right there, instead of constantly switching between dozens of tabs."
<footer>{e(partner['name'])}</footer></blockquote>

<h2>What is still manual, and what I would change</h2>
<ul class="plain">
<li>Checking whether a book already has a Russian edition is manual. The automated check was not reliable enough, so I removed it.</li>
<li>I start and watch the run and send her the report. That suits one editor. A second user would need a hosted version.</li>
<li>Her feedback comes back as structured Markdown with an import preview. It works, but a review screen inside the report would remove a step.</li>
<li>The 44-of-209 figure is matched by title and date. I would add an explicit "came from AutoScout" mark at the moment she files a request.</li>
</ul>

<h2>Code</h2>
<p>The working repository is private because it holds the editor's notes. A public snapshot with the code and tests is at
<a href="{auto['links']['code']}">github.com/chillyweather/as-snapshot</a>. The earlier, longer write-up is
<a href="{auto['links']['case_study']}">on the blog</a>.</p>
"""
page("work/autoscout", "AutoScout case study | Dmitri Dmitriev", autoscout,
     "AutoScout: an agent-operated nightly book scouting system. Problem, decisions, evals and results.", "work/")

# ---------------------------------------------------------------- tidy
tidy = PROJ["tidy-ds-toolbox"]
tidy_html = f"""
<p class="eyebrow">Case study · Kido · {e(tidy['dates'])}</p>
<h1>Tidy DS Toolbox: internal tools for a design-system studio</h1>
<p class="lede">A TypeScript and React suite of 12 Figma modules that the studio's designers used every day.</p>
{links_row(tidy, '../../')}
<dl class="kv">
<dt>My role</dt><dd>Full-stack developer at Kido (Matter Design Ltd.). I joined as a UI/UX designer and moved into engineering after an early automation project succeeded. I owned architecture, backend and releases, working alongside a UI engineer.</dd>
<dt>Clients</dt><dd>{', '.join(tidy['clients'])}</dd>
<dt>Stack</dt><dd>{', '.join(tidy['stack'])}</dd>
</dl>
<h2>The problem</h2>
<p>Design-system work is full of repeated manual steps: documenting components, tagging spacing, writing release notes, auditing files.
Each one is small, and together they took the designers hours a week.</p>
<h2>What I built</h2>
<ul class="plain">
<li><b>The Toolbox.</b> Twelve modules in one plugin, each fixing one manual step I had watched a designer do.</li>
<li><b>A release-notes plugin for Palo Alto Networks.</b> I worked through the release process with the client's design-system lead first. The plugin was still in use in spring 2026.</li>
<li><b>An MCP server and Figma bridge.</b> Twelve typed, individually tested operations that let coding agents read and change design files, with timeouts, response-size limits and network restrictions.</li>
<li><b>An analytics service.</b> Node.js and Express on PostgreSQL, with event validation, access controls, migrations and SQL views, built to measure which modules were really used.</li>
</ul>
<h2>A decision I am glad about</h2>
<p>Tidy Guide began as a full documentation platform: Figma plugins, a React viewer and an Express and MongoDB backend that I owned.
Watching how it was used showed that people needed a small part of it. I cut it down to a Lite version, and that is the one the studio adopted.
The full story is in <a href="{tidy['links']['case_study']}">The plugin that could have been</a>.</p>
<h2>What I would change</h2>
<p>I built the analytics service late. Had it shipped with the first modules, the decision to simplify Tidy Guide would have come months earlier and with numbers behind it.</p>
"""
page("work/tidy-ds-toolbox", "Tidy DS Toolbox case study | Dmitri Dmitriev", tidy_html,
     "Tidy DS Toolbox: 12 Figma tools, an MCP server and client plugins built at Kido.", "work/")

# ---------------------------------------------------------------- editorial memory
em = PROJ["editorial-memory"]
em_html = f"""
<p class="eyebrow">In progress · {e(em['dates'])}</p>
<h1>Editorial memory: retrieval over an editor's past decisions</h1>
<p class="lede">A RAG component for AutoScout that answers "have we seen something like this, and what did she decide?"</p>
{links_row(em, '../../')}
<h2>Why</h2>
<p>AutoScout stores every decision the editor makes. A new book is easier to judge next to the similar ones she already accepted or rejected, with her reasons.</p>
<h2>Approach</h2>
<ul class="plain">
<li><b>Benchmark first.</b> A frozen set of questions with known relevant records, scored with recall@5 and MRR, exists before any retrieval is tuned.</li>
<li><b>Written by hand.</b> I type the core code myself with LangChain, LangGraph and LangSmith, so I can defend every line of it.</li>
<li><b>Private data stays private.</b> The editor's notes never go into the public repository. Public examples are invented.</li>
</ul>
<h2>Status</h2>
<p>The metrics, the benchmark harness and their tests are written. Results will be published here with the numbers when the comparison of retrieval methods is done.</p>
"""
page("work/editorial-memory", "Editorial memory | Dmitri Dmitriev", em_html,
     "Editorial memory: a benchmark-first RAG build for AutoScout with LangChain, LangGraph and LangSmith.", "work/")

# ---------------------------------------------------------------- builder kit
bk = PROJ["builder-kit"]
bk_html = f"""
<p class="eyebrow">Learning project · {e(bk['dates'])} · {e(bk['status'])}</p>
<h1>Builder Kit: a remote MCP server on Cloudflare Workers</h1>
<p class="lede">{e(bk['one_line'])}</p>
{links_row(bk, '../../')}
<h2>What it is</h2>
<p>Six tools behind one MCP endpoint over Streamable HTTP: list and fetch app templates from R2, register, list and delete apps in D1, and a feature flag in KV.
I built it in two days to learn the Cloudflare platform properly, and I use it from Claude Code.</p>
<h2>Decisions</h2>
<ul class="plain">
<li><b>Sign-in through Cloudflare Access with OAuth and PKCE,</b> and the Worker verifies the Access JWT itself instead of trusting the edge.</li>
<li><b>Every query is scoped to its owner.</b> A test tries to delete another user's app and must fail.</li>
<li><b>Zod schemas on every tool input.</b></li>
<li><b>19 integration tests run in the Workers runtime,</b> and GitHub Actions type-checks, lints, tests and deploys on merge, including D1 migrations with a scoped API token.</li>
</ul>
<h2>What I would add before calling it production</h2>
<p>An audit log, rate limiting with Durable Objects in place of the simple KV counter, a staging environment and alerts.</p>
"""
page("work/builder-kit", "Builder Kit | Dmitri Dmitriev", bk_html,
     "Builder Kit: a remote MCP server on Cloudflare Workers with OAuth, per-user isolation and CI/CD.", "work/")

# ---------------------------------------------------------------- how I build
how = f"""
<h1>How I build</h1>
<p class="lede">Coding agents write most of my code. These are the rules that make the result dependable.</p>
<h2>1. Start with the person, not the tool</h2>
<p>I watch the work being done and ask where it hurts. AutoScout started from an editor's voice notes, and the Toolbox from sitting beside designers.
The first version is the smallest thing that removes one real step.</p>
<h2>2. Write it down before building</h2>
<p>Each piece of work starts as a written issue: what changes, why, and how we will know it worked.
Decisions that shape the system go into architecture decision records. AutoScout has 21.</p>
<h2>3. Decide what must be deterministic</h2>
<p>A model writes descriptions and scores fit. Code does everything that has to be right every time:
schema validation of model output, re-fetching cited pages, matching by ISBN, importing decisions.
When a check cannot be sure, it fails closed and shows nothing.</p>
<h2>4. Prove it offline</h2>
<p>AutoScout has about 14,600 tests that run without network access, plus a check that two runs on the same fixtures produce identical output.
That is what lets agents change the code quickly without breaking the nightly run.</p>
<h2>5. Measure model changes before they go live</h2>
<p>A new model or prompt runs in shadow mode beside the current one and is compared against real decisions.
The fit model went live only after 14 runs showed AUC moving from 0.61 to 0.75.</p>
<h2>6. Two agents, one human</h2>
<p>One agent takes an issue, works in an isolated directory, runs the checks and opens a pull request.
A different agent reviews it independently. Agreed findings are fixed and reviewed again.
Clean pull requests merge on their own, and unresolved findings and product decisions come back to me.</p>
<h2>7. Keep the user in charge</h2>
<p>The editor makes every editorial choice. The system shows its evidence, marks what is weak and records what she decided.</p>
<p><a href="../work/autoscout/">See these rules at work in AutoScout</a></p>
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
<h1>For recruiters and hiring managers</h1>
<p class="lede">Everything you need in one minute.</p>
<dl class="kv">
<dt>Looking for</dt><dd>{', '.join(P['target_roles'])}</dd>
<dt>Location</dt><dd>{e(P['location'])}. {', '.join(P['work_modes'])}.</dd>
<dt>Languages</dt><dd>{e(langs)}</dd>
<dt>Core stack</dt><dd>TypeScript, Node.js, Python, React, PostgreSQL, MCP servers, LLM workflows and evals, Docker, CI/CD</dd>
<dt>Available</dt><dd>Now</dd>
</dl>
<h2>Proof in three links</h2>
<ul class="plain">
<li><a href="../work/autoscout/">AutoScout case study</a>: a system in nightly production with a real user and measured results.</li>
<li><a href="{auto['links']['code']}">AutoScout code snapshot</a>: about 14,600 tests and the decision records.</li>
<li><a href="../work/tidy-ds-toolbox/">Tidy DS Toolbox</a>: internal tools and enterprise client delivery at Kido.</li>
</ul>
<h2 id="contact">Contact</h2>
<p>The fastest way is a message on <a href="{L['linkedin']}">LinkedIn</a> (linkedin.com/in/dmitridmitriev). My CV is available on request.</p>
<div class="cta"><a class="btn primary" href="{L['linkedin']}">Message me on LinkedIn</a><a class="btn" href="{L['github']}">GitHub</a></div>
<h2>Referring me to someone?</h2>
<p>Copy this:</p>
<div class="copybox">{e(blurb)}</div>
"""
page("hire", "Hire me | Dmitri Dmitriev", hire,
     "Target roles, location, stack, proof links and contact for Dmitri Dmitriev, product engineer.", "hire/")

shutil.copy(HERE / "style.css", OUT / "style.css")
public = json.loads(json.dumps({k: v for k, v in DATA.items() if k != "_about"}))
for _p in public["projects"]:
    for _r in _p.get("results", []):
        _r.pop("caveat", None)
(OUT / "portfolio.json").write_text(json.dumps(public, indent=2, ensure_ascii=False))
print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))
(OUT / "CNAME").write_text("dmdz.dev\n")
(OUT / ".nojekyll").write_text("")
