# -*- coding: utf-8 -*-
"""Build fraudbad.com into ./site as flat static files (GitHub Pages serves /slug from slug.html)."""
import html, json, os, shutil, re, urllib.parse
from content import GSC_FILE, INDEXNOW_KEY
from content import (UPDATED, UPDATED_HUMAN, SITE, CTA_URL, SOCIALS, S, TIERS, LEVELS, CASES,
                     DIVE_ROWS, DIVE, DARK_MONEY, LOCAL_TYPES)
import content_soft  # noqa: F401  (adds soft-fraud cases, tiers and sources)
from content_soft import TYPES, SIGNALS, SOFT_BIG, BLANK, SHORT, BLANK_TOTAL, SHORT_TOTAL, TOP_TOTAL, SIG
import content_more as M  # official improper-payment ledger + round-3 cases

OUT = os.path.join(os.path.dirname(__file__), "site")
ASSETS = os.path.join(os.path.dirname(__file__), "assets")
V = "20261122a"
e = lambda s: html.escape(str(s), quote=True)

LEVEL_ORDER = {"federal": 0, "state": 1, "local": 2}
ORDER = [
    # hard fraud
    "federal-fraud-estimate", "pandemic-unemployment-fraud", "ppp-eidl-loan-fraud", "employee-retention-credit",
    "operation-gold-rush", "health-care-fraud-takedown-2026", "minnesota-medicaid-programs", "california-unemployment-fraud",
    "michigan-unemployment-fraud", "arizona-sober-living-fraud", "washington-unemployment-theft", "feeding-our-future",
    "mississippi-welfare-scandal", "los-angeles-hospice-fraud", "false-claims-act-2025", "snap-card-skimming",
    # soft fraud
    "improper-payments-since-2003", "medicare-advantage-overpayments", "health-care-waste", "tax-gap", "unfixed-gao-savings",
    "federal-debt-never-collected", "improper-payments-2025", "data-existed-nobody-checked", "september-spending-rush",
    "california-high-speed-rail", "contracts-with-no-description", "sentinel-icbm-overrun", "weapons-cost-overruns",
    "federal-it-legacy-systems", "medicare-medicaid-no-receipts", "pentagon-failed-audits", "social-security-overpayments",
    "shuttered-venue-grants", "afghanistan-reconstruction", "tax-credit-errors", "snap-payment-errors",
    "hud-rental-assistance-unverified", "honolulu-rail", "second-avenue-subway", "medicare-generic-drug-prices",
    "new-york-unemployment-overpayments", "los-angeles-homelessness-spending"]
_by = {c["slug"]: c for c in CASES}
assert sorted(ORDER) == sorted(_by), "ORDER must list every case exactly once"
ORDERED = [_by[s] for s in ORDER]
# Date each case was added (a case dict may also carry its own "added"); drives the home strip and the feed.
ADDED = {c["slug"]: "2026-11-08" for c in CASES}
ADDED.update({c["slug"]: "2026-11-09" for c in content_soft.NEW_SOFT + M.NEW})
for _c in CASES:
    ADDED[_c["slug"]] = _c.get("added", ADDED[_c["slug"]])
PROGRAM_LINKS = {}  # (agency, program) -> /program/<slug>
EXTRA_URLS = []  # pages added by pages_more (program, agency, year, data, about...)

STAMP = {"confirmed": "CONFIRMED", "charged": "CHARGED", "settled": "SETTLED", "estimated": "NO RECEIPT",
         "noproof": "NO RECEIPT", "frozen": "FROZEN", "unauditable": "UNAUDITABLE",
         "overrun": "OVER BUDGET", "unfixed": "NOT FIXED", "measured": "MEASURED", "uncollected": "UNCOLLECTED"}


def src_title(sid):
    t, pub, date, url = S[sid]
    return f"{pub}, {date}: {t}"


BRAND = " | FraudBad"


def fit_title(title, limit=70):
    """SEO-STANDARD.md: one clear title per page, short enough to show in full. `title` may be a list of candidates,
    best first; the first that fits wins, with the brand dropped before anything is cut."""
    cands = list(title) if isinstance(title, (list, tuple)) else [title]
    for c in cands + [c[:-len(BRAND)] for c in cands if c.endswith(BRAND)]:
        if len(c) <= limit:
            return c
    c = cands[-1][:-len(BRAND)] if cands[-1].endswith(BRAND) else cands[-1]
    return c[:limit - 1].rsplit(" ", 1)[0].rstrip(",:;—–-") + "…"


def fit_desc(desc, limit=165):
    if len(desc) <= limit:
        return desc
    cut = desc[:limit]
    end = max(cut.rfind(". "), cut.rfind("? "))
    if end >= 70:
        return cut[:end + 1]
    return cut[:limit - 1].rsplit(" ", 1)[0].rstrip(",:;—–-") + "…"


def head(title, desc, path, og, jsonld=None, extra=""):
    title, desc = fit_title(title), fit_desc(desc)
    url = SITE + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a1f44">
<meta property="og:type" content="{ 'article' if path.count('/')==1 and path!='/' and path not in ('/transparency','/method') else 'website'}">
<meta property="og:site_name" content="FraudBad">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{SITE}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/{og}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/anton-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v={V}">
<script defer src="https://rsio.org/vital.js" data-site="fraudbad.com"></script>
<script defer src="https://rsio-capi.cuelayer.workers.dev/p.js?site=fraudbad.com"></script>
{ld}{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(active=""):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f"""<header class="top"><div class="wrap">
<a class="mark" href="/" aria-label="FraudBad home"><span class="f">Fraud</span><span class="b">Bad</span><small>No taxation without receipts</small></a>
<nav class="nav" aria-label="Main">{a('/#cases','The cases','cases')}{a('/soft-fraud','Soft fraud','soft')}{a('/ledger','The ledger','ledger')}{a('/transparency','Where receipts stop','transparency')}{a('/method','How we judge','method')}<a class="btn sm" href="__SIGN_nav__" data-vital-event="signup_started">Sign the Receipts Act</a></nav>
</div></header>
"""


def social_links():
    return " ".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in SOCIALS)


def america_accepts_posts():
    """Plan 0.7: True once america.co answers fraudbad.com's preflight (OPTIONS 204/200 with
    Access-Control-Allow-Origin: https://fraudbad.com). FB_INLINE=1/0 forces it. Any rebuild after america.co ships
    0.7 turns the red band's on-page form on; until then the band keeps its plain link."""
    if os.environ.get("FB_INLINE") in ("0", "1"):
        return os.environ["FB_INLINE"] == "1"
    import subprocess
    try:
        out = subprocess.run(["curl", "-s", "-i", "-X", "OPTIONS", "--max-time", "15", "https://america.co/api/newsletter",
                              "-H", "Origin: https://fraudbad.com", "-H", "Access-Control-Request-Method: POST",
                              "-H", "Access-Control-Request-Headers: content-type"], capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return False
    head = out.split("\r\n\r\n")[-2] if out.count("\r\n\r\n") >= 1 else out
    status = re.search(r"^HTTP/\S+ (\d{3})", head, re.M)
    acao = re.search(r"^access-control-allow-origin:\s*(\S+)", head, re.I | re.M)
    return bool(status and status.group(1) in ("200", "204") and acao and acao.group(1) == "https://fraudbad.com")


INLINE_SIGN = america_accepts_posts()
print(f"on-page sign form: {'on' if INLINE_SIGN else 'off (america.co does not accept fraudbad.com posts yet)'}")


def cta():
    link_cls = "sign-alt" if INLINE_SIGN else "btn white"
    link_txt = "Or sign on America.co ↗" if INLINE_SIGN else "Sign the Receipts Act ↗"
    form_hidden = "" if INLINE_SIGN else " hidden"
    return f"""<section class="cta" aria-labelledby="cta-h"><div class="wrap">
<div>
<p class="kicker">America.co · The RECEIPTS Act</p>
<h2 id="cta-h">Want to stop it?<span>Sign the Receipts Act.</span></h2>
<p class="cta-line" data-b="Every number on this site was counted after the money was already spent. The RECEIPTS Act starts with one rule: when the government buys from GSA's catalog for over $25,000, it publishes the price next to what other agencies paid for the same thing. Add your name.">Public money should come with a receipt anyone can check. The RECEIPTS Act starts with one rule for federal purchases over $25,000 from GSA's buying catalog: publish the price paid next to what other agencies paid for the same thing.</p>
</div>
<div class="side">
<a class="{link_cls}" href="__SIGN_band__" data-sign-link data-vital-event="signup_started">{link_txt}</a>
<form class="inline-sign" data-inline-sign{form_hidden}>
<p class="sign-count" data-sign-count hidden></p>
<div class="honey" aria-hidden="true"><label for="fb-website">Leave this blank</label><input type="text" id="fb-website" name="websiteAddress" tabindex="-1" autocomplete="off"></div>
<label for="fb-name">Your name <span>(optional)</span></label><input type="text" id="fb-name" name="name" autocomplete="name" maxlength="100" placeholder="Full name">
<label for="fb-email">Email address</label><input id="fb-email" type="email" name="email" autocomplete="email" maxlength="254" placeholder="you@example.com" data-vital-event="signup_started" required>
<label class="consent" for="fb-consent"><input id="fb-consent" type="checkbox" name="consent" required><span>I support the RECEIPTS Act working draft and want the America.co newsletter, including updates on this proposal and upcoming events. I can unsubscribe at any time. <a href="https://america.co/privacy#newsletter-preferences">Privacy &amp; preferences</a>.</span></label>
<button class="btn white" type="submit" data-vital-event="signup_started">Sign &amp; subscribe <span aria-hidden="true">→</span></button>
<p class="fine">Support for a citizen-authored working draft. Your email and signature stay private. Unsubscribe at any time.</p>
</form>
<p class="sign-status" data-sign-status role="status" aria-live="polite" aria-atomic="true"></p>
<p class="follow">Follow the movement: {social_links()}</p>
<p class="note">A citizen-authored working draft hosted on America.co. It has not been introduced in Congress.</p>
</div>
</div></section>
"""


def footer():
    return f"""<footer class="foot"><div class="wrap">
<div><a class="mark" href="/"><span class="f">Fraud</span><span class="b">Bad</span></a>
<p style="margin-top:14px">An independent public-interest site. Not a government website. Every figure links to the auditor, inspector general, court record or agency report it came from.</p></div>
<nav aria-label="Site"><a href="/#cases">All cases</a><a href="/hard-fraud">Hard fraud</a><a href="/soft-fraud">Soft fraud</a><a href="/cases/federal">Federal cases</a><a href="/cases/state">State cases</a><a href="/cases/local">Local cases</a><a href="/ledger">Every program's error rate</a><a href="/agencies">All agencies</a><a href="/programs">All programs</a><a href="/years">By fiscal year</a><a href="/transparency">Where the receipts stop</a><a href="/method">How we judge cases</a><a href="/answers/">Answers</a><a href="/contracts">Contract explorer</a><a href="/states">Every state, ranked</a><a href="/state-audits">State single audits</a><a href="/your-share">Your share</a><a href="/data">Open data</a><a href="/pricing" data-vital-event="offer_clicked">Research Pro</a><a href="/about">About</a><a href="/lead">Lead this vision</a><a href="/corrections">Corrections</a><a href="__SIGN_footer__" data-vital-event="signup_started">Sign the Receipts Act</a></nav>
<nav aria-label="America.co"><a href="https://america.co/">America.co</a>{''.join(f'<a href="{u}" rel="noopener">{n}</a>' for n,u in SOCIALS)}<a href="https://america.co/work-with-us">Send a correction</a></nav>
<p class="fine">Updated {UPDATED_HUMAN}. Charges are accusations; everyone charged is presumed innocent until proven guilty. Improper payments are not all fraud — each page says what kind of number it is.</p>
</div></footer>
<div class="signbar" aria-hidden="true"><span>Want to stop it?</span><a class="btn sm" href="__SIGN_bar__" tabindex="-1" data-vital-event="signup_started">Sign the Receipts Act</a></div>
<script src="/site.js?v={V}" defer></script>
</body></html>
"""


def receipt(lines, redact=None, head_title="Public receipt", head_sub="", foot=("fraudbad.com", "No taxation without receipts"), stamp="NO RECEIPT", link_mode="anchor", srcmap=None, flat=False):
    lis = []
    for label, val, sid in lines:
        if link_mode == "anchor" and srcmap is not None:
            n = srcmap[sid]
            sup = f'<sup class="n"><a href="#s-{n}" title="{e(src_title(sid))}">{n}</a></sup>'
        else:
            sup = f'<sup class="n"><a href="{e(S[sid][3])}" rel="noopener" title="{e(src_title(sid))}">↗</a></sup>'
        lis.append(f'<li><span class="r-label">{e(label)}</span><span class="r-dots"></span><span class="r-val">{e(val)}</span>{sup}</li>')
    if redact:
        lab, say = redact
        lis.append(f'<li class="redact"><span class="r-label">{e(lab)}</span><span class="r-dots"></span><span class="r-val" data-say="{e(say)}">████████████████</span></li>')
    cls = "receipt flat" if flat else "receipt"
    return f"""<div class="{cls}" role="group" aria-label="{e(head_title)}">
<div class="r-head"><b><span class="f">Fraud</span>Bad</b>{e(head_title)}{('<br>'+e(head_sub)) if head_sub else ''}</div>
<ol class="r-lines">{''.join(lis)}</ol>
<div class="r-foot"><span>{e(foot[0])}</span><span>{e(foot[1])}</span></div>
<div class="stamp" aria-hidden="true">{e(stamp)}</div>
</div>"""


def type_chip(t):
    return f'<span class="ty ty-{t}" title="{e(TYPES[t][1])}">{e(TYPES[t][0])}</span>'


def tier_chip(t):
    return f'<span class="tier t-{t}" title="{e(TIERS[t][1])}">{e(TIERS[t][0])}</span>'


def card(c):
    return f"""<a class="card card-{c['type']}" href="/{c['slug']}" data-level="{c['level']}" data-type="{c['type']}" data-tier="{c['tier']}">
<div class="card-top">{type_chip(c['type'])}<span class="lvl">{LEVELS[c['level']]} · {e(c['place'])}</span></div>
<div class="card-fig">{e(c['fig'])}<small>{e(c['scale'])}</small></div>
<h3>{e(c['title'])}</h3>
<div class="card-place">{tier_chip(c['tier'])}</div>
<span class="card-go">Open the receipt →</span>
</a>"""


ORG_LD = {"@context": "https://schema.org", "@type": "Organization", "name": "FraudBad", "url": SITE,
          "logo": SITE + "/icon-512.png", "sameAs": [u for _, u in SOCIALS], "email": "press@fraudbad.com",
          "parentOrganization": {"@type": "Organization", "name": "America House, Inc.", "url": "https://america.co"}}


def breadcrumb_ld(*items):
    """Build a canonical Schema.org BreadcrumbList from (name, path) tuples."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": SITE + (path if path.startswith("/") else "/" + path)}
            for i, (name, path) in enumerate(items, 1)
        ],
    }


SIGN_BASE = CTA_URL.split("#")[0]


def page_slug(path):
    """The case/page tag carried on every Sign link: index.html -> home, program/x.html -> program-x."""
    s = path[:-5] if path.endswith(".html") else path
    return "home" if s == "index" else s.replace("/", "-")


def tag_sign_links(path, text):
    slug = page_slug(path)
    for pos in ("nav", "band", "footer", "inline", "bar"):
        text = text.replace(f"__SIGN_{pos}__", f"{SIGN_BASE}?ref=fraudbad&amp;case={slug}&amp;pos={pos}#sign")
    # Gate (plan item 0.2): every link to the signing page must say where it came from.
    for m in re.finditer(r'href="(https://america\.co/receipts-act[^"]*#sign)"', text):
        if "ref=fraudbad" not in m.group(1) or "case=" not in m.group(1):
            raise SystemExit(f"untagged Sign link in {path}: {m.group(1)}")
    if "__SIGN_" in text:
        raise SystemExit(f"unknown Sign placeholder in {path}")
    return text


def own_brand_nofollow(text):
    """Jack's SEO rule (SEO-STANDARD.md): never pass ranking between his own sites. Links to america.co stay as plain
    calls to action, marked rel="nofollow"."""
    def fix(m):
        a = m.group(0)
        if 'href="https://america.co' not in a:
            return a
        r = re.search(r'rel="([^"]*)"', a)
        if r:
            return a if "nofollow" in r.group(1).split() else a.replace(r.group(0), f'rel="{r.group(1)} nofollow"')
        return a[:-1] + ' rel="nofollow">'
    return re.sub(r"<a\b[^>]*>", fix, text)


def write(path, text):
    if path.endswith(".html"):
        text = own_brand_nofollow(tag_sign_links(path, text))
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


# ---------------------------------------------------------------- home
def new_strip():
    newest = max(ADDED.values())
    fresh = sorted([c for c in ORDERED if ADDED[c["slug"]] == newest], key=lambda c: -c["sort"])[:6]
    import datetime as _dt
    when = _dt.date.fromisoformat(newest).strftime("%b %-d, %Y")
    links = "".join(f'<a href="{h}">{t} →</a>' for h, t in (
        ("/hard-fraud", "Hard fraud cases"), ("/ledger", "Every program's error rate"),
        ("/agencies", "All 27 agencies"), ("/programs", "All 114 programs"),
        ("/years", "FY2004–FY2026 timeline"), ("/states", "Every state, ranked"),
        ("/contracts", "The 100 biggest contracts"), ("/answers/", "Straight answers"),
    ))
    return f"""<section class="sec new-strip" aria-labelledby="new-h"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Added {when}</p><h2 id="new-h">New this week</h2></div><p class="new-links">{links}</p></div>
<div class="grid">{"".join(card(c) for c in fresh)}</div></div></section>"""


def build_home():
    counts = {k: sum(1 for c in CASES if c["level"] == k) for k in LEVELS}
    tcounts = {k: sum(1 for c in CASES if c["type"] == k) for k in TYPES}
    hero_lines = [
        ("Federal spending, FY2026", "$7,395,799,983,313", "mts"),
        ("Lost to fraud each year (GAO est.)", "$233B–$521B", "gao_fraud"),
        ("Paid in error, FY2025", "$186,000,000,000", "gao_ip"),
        ("Pentagon audits passed", "0 of 8", "dn_audit"),
        ("Grant dollars with no local trail", "74%", "pogo"),
    ]
    stats = [
        ("$186B", "paid in error by federal agencies in fiscal 2025", "gao_ip"),
        ("0 for 8", "Pentagon financial audits passed since 2018", "dn_audit"),
        ("74%", "of federal grant dollars can't be traced to a local place", "pogo"),
        (f"${M.CUM/1e12:.2f}T", f"paid wrong or without proof since {M.FIRST_YEAR} — the soft fraud nobody adds up", "pa_data"),
    ]
    stat_html = "".join(
        f'<div class="stat"><b>{e(n)}</b><p>{e(t)}</p><span class="src"><a href="{e(S[sid][3])}" rel="noopener">{e(S[sid][1])}, {e(S[sid][2])}</a></span></div>'
        for n, t, sid in stats)
    mini = ['<div></div>'] + [f'<div class="mh">{DIVE[c]["label"]}<span>{e(DIVE[c]["sub"])}</span></div>' for c in ("federal", "state", "local")]
    first_dark = {}
    for c in ("federal", "state", "local"):
        for i, (rk, _, _) in enumerate(DIVE_ROWS):
            if DIVE[c]["cells"][rk][0] == "dark":
                first_dark[c] = i; break
    for i, (rk, rl, _) in enumerate(DIVE_ROWS):
        mini.append(f'<div class="ml">{e(rl)}</div>')
        for c in ("federal", "state", "local"):
            stt = DIVE[c]["cells"][rk][0]
            fd = " first" if first_dark.get(c) == i else ""
            mini.append(f'<div class="mc {stt}{fd}">{ {"open":"Visible","partial":"Partly","dark":"Dark"}[stt] }</div>')
    mini_html = "".join(mini)
    cards = "\n".join(card(c) for c in ORDERED)
    soft_tiles = "".join(f'<a class="big" href="/{slug}"><b>{e(n)}</b><span>{e(t)}</span><i class="src">{e(S[sid][1])}</i></a>' for n, t, slug, sid in SOFT_BIG)
    legend = "".join(f'<div style="display:flex;gap:8px;align-items:center">{tier_chip(t)}<span class="t">{e(TIERS[t][1].split(".")[0])}.</span></div>' for t in TIERS)
    ld = [ORG_LD,
          {"@context": "https://schema.org", "@type": "WebSite", "name": "FraudBad", "url": SITE,
           "description": "Every major case of federal, state and local fraud, sourced, and a map of where public spending records stop."},
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Mega-fraud cases",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{c['slug']}", "name": c["title"]} for i, c in enumerate(ORDERED)]}]
    title = "Government Spending Fraud Cases by State & Agency | FraudBad"
    desc = f"Track {len(CASES)} U.S. government spending fraud cases and ${M.CUM/1e12:.2f}T in federal improper payments by state, agency, and program — every figure cited to OIG, DOJ, and GAO."
    body = f"""{header('cases')}
<main id="main">
<section class="hero"><div class="wrap">
<div>
<p class="kicker">No taxation without receipts</p>
<h1>$233–521 billion<span class="u">lost to fraud every year</span></h1>
<p class="lede">That's the federal government's own estimate. Below is every case big enough to matter — sourced to the auditors, inspectors general and courts that found it — and a map of where the receipts stop.</p>
<p class="soft-line">And that only counts the crimes. <a href="/soft-fraud">Soft fraud</a> — paying without proof, overpaying, paying twice, never collecting — runs into the trillions.</p>
<div class="actions"><a class="btn" href="#cases" data-vital-event="offer_clicked">See every case ↓</a><a class="btn ghost" href="/soft-fraud" data-vital-event="offer_clicked">Soft fraud →</a><a class="btn ghost" href="/transparency" data-vital-event="offer_clicked">Where the receipts stop →</a></div>
<div class="ticker" data-ticker aria-live="off"><span>Since you opened this page, at GAO's estimated rate</span><b>$0–$0</b><span>Based on GAO's estimate of $233B–$521B a year (2018–2022 data)</span></div>
</div>
{receipt(hero_lines, ("Itemized receipt", "NOT AVAILABLE"), "Federal spending", "Fiscal year 2026", link_mode="direct")}
</div></section>
<section class="stats" aria-label="Key numbers"><div class="wrap">{stat_html}</div></section>
{new_strip()}
<section class="sec" id="cases"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">{len(CASES)} cases</p><h2>The cases</h2></div>
<p>Every case here was found by an auditor, an inspector general, a prosecutor, a court or the agency that paid the money. Each page shows the numbers, where they came from, and how sure anyone can be.</p></div>
<div class="filterbar">
<div class="filters" role="group" aria-label="Filter by kind">
<button class="chip" data-group="type" data-filter="all" aria-pressed="true" data-vital-event="tool_used">All<span class="c">{len(CASES)}</span></button>
<button class="chip" data-group="type" data-filter="hard" aria-pressed="false" data-vital-event="tool_used">Hard fraud<span class="c">{tcounts['hard']}</span></button>
<button class="chip" data-group="type" data-filter="soft" aria-pressed="false" data-vital-event="tool_used">Soft fraud<span class="c">{tcounts['soft']}</span></button>
</div>
<div class="filters" role="group" aria-label="Filter by level">
<button class="chip" data-group="level" data-filter="all" aria-pressed="true" data-vital-event="tool_used">Every level</button>
<button class="chip" data-group="level" data-filter="federal" aria-pressed="false" data-vital-event="tool_used">Federal<span class="c">{counts['federal']}</span></button>
<button class="chip" data-group="level" data-filter="state" aria-pressed="false" data-vital-event="tool_used">State<span class="c">{counts['state']}</span></button>
<button class="chip" data-group="level" data-filter="local" aria-pressed="false" data-vital-event="tool_used">Local<span class="c">{counts['local']}</span></button>
</div></div>
<div class="grid" style="margin-top:22px">{cards}</div>
<div class="legend" aria-label="How sure we are">{legend}</div>
</div></section>
<section class="sec soft-teaser" aria-labelledby="soft-h"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:#ff4438">Bigger than the crimes</p><h2 id="soft-h">Soft fraud</h2></div>
<p>Money lost without anyone breaking a law: paid without proof, paid too much, paid twice, lost track of, or never collected. Each of these is an official or peer-reviewed number.</p></div>
<div class="big-grid">{soft_tiles}</div>
<p style="margin-top:26px"><a class="btn" href="/soft-fraud" data-vital-event="offer_clicked">How we search for soft fraud →</a></p>
</div></section>
<section class="sec" style="background:#fff;border-top:1px solid var(--rule)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Federal · State · Local</p><h2>Where the receipts stop</h2></div>
<p>You can see the total. Follow a dollar down and the trail goes dark: who got paid next, what was bought, and whether it ever showed up.</p></div>
<div class="mini" role="group" aria-label="How far you can follow a public dollar">{mini_html}</div>
<p style="margin-top:26px"><a class="btn ink" href="/transparency" data-vital-event="offer_clicked">See the full map →</a></p>
</div></section>
<section class="sec" style="background:var(--paper-2);border-top:1px solid var(--rule)" aria-labelledby="pro-h"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">For newsrooms, analysts &amp; oversight teams</p><h2 id="pro-h">Download the full dataset or commission a dossier</h2></div>
<p>Public records on <a href="/data">/data</a> remain free under CC BY 4.0. Need the joined 50-state archive, ongoing federal update alerts, or a custom cited agency audit?</p></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;margin-top:20px">
<div style="background:#fff;border:1px solid var(--rule);border-radius:8px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;gap:14px">
<div><p class="kicker" style="color:var(--red);margin-bottom:6px">One-time download</p><h3 style="margin:0 0 8px">50-State Fraud Dataset (CSV + JSON)</h3><p style="font:700 26px/1.1 var(--mono);margin:0 0 10px">$29</p><p style="margin:0">Joined package of all {len(CASES)} cases, the ${M.CUM/1e12:.2f}T FY{M.FIRST_YEAR}–FY{M.LFY} improper-payment ledger, 51-state audit rankings, and full citation index.</p></div>
<a class="btn sm" href="https://buy.stripe.com/5kQcN66D83ZO9yYesdd7s3t" rel="noopener" data-vital-event="offer_clicked">Get Dataset ($29) →</a>
</div>
<div style="background:#fff;border:1.5px solid var(--ink);border-radius:8px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;gap:14px">
<div><p class="kicker" style="color:var(--red);margin-bottom:6px">Monthly subscription</p><h3 style="margin:0 0 8px">FraudBad Research Pro</h3><p style="font:700 26px/1.1 var(--mono);margin:0 0 10px">$19/mo</p><p style="margin:0">Ongoing dataset refreshes, agency &amp; state improper-payment alerts when GAO, OIG, or OMB files update, plus bulk export requests.</p></div>
<a class="btn sm" href="https://buy.stripe.com/28E7sMgdI0NC12sdo9d7s3u" rel="noopener" data-vital-event="offer_clicked">Start Research Pro ($19/mo) →</a>
</div>
<div style="background:#fff;border:1px solid var(--rule);border-radius:8px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;gap:14px">
<div><p class="kicker" style="color:var(--red);margin-bottom:6px">Bespoke audit packet</p><h3 style="margin:0 0 8px">Custom Agency or State Dossier</h3><p style="font:700 26px/1.1 var(--mono);margin:0 0 10px">$199</p><p style="margin:0">Cited investigative briefing compiling GAO, OIG, DOJ, and USAspending records for one federal agency, program, or state.</p></div>
<a class="btn ink sm" href="https://buy.stripe.com/fZuaEY6D82VKdPegAld7s3v" rel="noopener" data-vital-event="offer_clicked">Order Custom Dossier ($199) →</a>
</div>
</div>
<p style="margin-top:18px"><a href="/pricing" data-vital-event="offer_clicked">Compare all research options &amp; FAQs →</a></p>
</div></section>
</main>
{cta()}{footer()}"""
    write("index.html", head(title, desc, "/", "og-home.png", ld) + body)


# Concise SEO overrides for cases whose display title or dek exceeds 70 / 165 chars (avoids awkward truncation)
CASE_TITLE_OVERRIDES = {
    "medicare-generic-drug-prices": "Medicare Generic Drug Overpayments: $3.6B in One Year | FraudBad",
    "california-high-speed-rail": "California High-Speed Rail: $33B Promised, Up to $231B | FraudBad",
}
CASE_DESC_OVERRIDES = {
    "medicare-generic-drug-prices": "An Annals of Internal Medicine study estimated Medicare could have saved $3.6 billion in one year by paying Mark Cuban Cost Plus Drug Company prices.",
    "data-existed-nobody-checked": f"{M.RC_FAIL/M.FYL*100:.0f}% of the government's ${M.FYL/1e9:,.1f}B in FY{M.LFY} improper payments went out because agencies failed to check data they already had access to.",
    "shuttered-venue-grants": "SBA's Shuttered Venue Operators Grants had $14.6B in outlays; in FY2025, SBA reported $5.83B improper and $4.24B unproven — a 68.9% combined error rate.",
}


# ---------------------------------------------------------------- case pages
def build_case(i, c):
    srcmap = {sid: n + 1 for n, sid in enumerate(c["sources"])}
    prev_c = ORDERED[i - 1] if i > 0 else ORDERED[-1]
    next_c = ORDERED[(i + 1) % len(ORDERED)]
    url = f"{SITE}/{c['slug']}"
    if c["slug"] in CASE_TITLE_OVERRIDES:
        title = [CASE_TITLE_OVERRIDES[c["slug"]]]
    else:
        title = [f"{c['fig']} {c['scale']}: {c['title']} | FraudBad", f"{c['fig']} {c['scale']}: {c['title']}", f"{c['title']} | FraudBad"]
    desc = CASE_DESC_OVERRIDES.get(c["slug"], c["dek"])
    happened = "".join(f"<p>{e(p)}</p>" for p in c["happened"])
    missed = "".join(f"<li>{e(m)}</li>" for m in c["missed"])
    sources = "".join(
        f'<li id="s-{srcmap[sid]}"><div><a href="{e(S[sid][3])}" rel="noopener">{e(S[sid][0])}</a><span class="src">{e(S[sid][1])} · {e(S[sid][2])}</span></div></li>'
        for sid in c["sources"])
    tweet = f"{c['fig']} {c['scale']}: {c['title']}. Want to stop it? Sign the Receipts Act."
    x_url = "https://x.com/intent/post?" + urllib.parse.urlencode({"text": tweet, "url": url})
    level_path = f"/cases/{c['level']}"
    level_label = f"{LEVELS[c['level']]} cases"
    related_html = __import__("pages_more").case_related_html(__import__("sys").modules[__name__], c)
    ld = [ORG_LD,
          {"@context": "https://schema.org", "@type": "Article", "headline": f"{c['fig']} {c['scale']}: {c['title']}",
           "description": desc, "url": url, "datePublished": ADDED.get(c["slug"], UPDATED), "dateModified": UPDATED,
           "image": f"{SITE}/og-{c['slug']}.png", "author": {"@type": "Organization", "name": "FraudBad", "url": SITE},
           "publisher": {"@type": "Organization", "name": "FraudBad", "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}},
           "citation": [S[s][3] for s in c["sources"]], "isAccessibleForFree": True},
          breadcrumb_ld(("Home", "/"), (level_label, level_path), (c["title"], f"/{c['slug']}"))]
    body = f"""{header()}
<main id="main">
<section class="case-hero"><div class="wrap">
<div>
<p class="crumbs"><a href="/">Home</a> / <a href="{level_path}">{e(level_label)}</a> / {e(c['place'])}</p>
<div class="tags">{type_chip(c['type'])}<span class="lvl">{LEVELS[c['level']]} · {e(c['place'])}</span>{tier_chip(c['tier'])}</div>
<p class="fig" aria-hidden="true">{e(c['fig'])}<small>{e(c['scale'])}</small></p>
<h1><span class="sr">{e(c['fig'])} {e(c['scale'])}: </span>{e(c['title'])}</h1>
<p class="lede">{e(c['dek'])}</p>
</div>
{receipt(c['receipt'], c['redact'], 'Public receipt', c['place'], stamp=STAMP[c['tier']], srcmap=srcmap)}
</div></section>
<section class="sec case-body"><div class="wrap">
<div>
<section><h2>What happened</h2>{happened}</section>
<section><h2>Why nobody caught it</h2><ul>{missed}</ul></section>
<section><h2>How sure are we?</h2><div class="sure">{tier_chip(c['tier'])}<p><strong>{e(TIERS[c['tier']][1])}</strong></p><p style="margin:0">{e(c['sure'])}</p></div></section>
{related_html}
<section><h2>Sources</h2><ol class="sources">{sources}</ol><p class="src" style="margin-top:14px">Spot an error? <a href="https://america.co/work-with-us">Send the source</a> and we'll fix it.</p></section>
</div>
<aside class="aside-card" aria-label="Share and act">
<div class="receipt flat static" style="padding:20px">
<p class="kicker" style="color:var(--red);margin-bottom:8px">Want to stop it?</p>
<p style="font:400 30px/1 var(--display);text-transform:uppercase;margin:0 0 14px">Sign the Receipts Act.</p>
<a class="btn" href="__SIGN_inline__" data-vital-event="signup_started">Sign it on America.co ↗</a>
</div>
<div class="share"><button class="btn ink sm" data-copy="{url}" data-vital-event="tool_used">Copy link</button><a class="btn ink sm" href="{e(x_url)}" rel="noopener" data-vital-event="offer_clicked">Post on X</a><button class="btn ink sm" data-share="{url}" data-vital-event="tool_used">Share</button><p class="status" aria-live="polite"></p></div>
<div class="receipt flat static" style="padding:18px;margin-top:16px">
<p class="kicker" style="color:var(--red);margin-bottom:6px">Research &amp; exports</p>
<p style="font-weight:700;margin:0 0 8px">Need the structured dataset or a custom state/agency dossier?</p>
<p style="font-size:14px;margin:0 0 12px">Get the joined 50-state CSV+JSON archive ($29), ongoing Research Pro updates ($19/mo), or a cited custom dossier ($199).</p>
<div style="display:flex;flex-wrap:wrap;gap:8px">
<a class="btn sm" href="https://buy.stripe.com/5kQcN66D83ZO9yYesdd7s3t" rel="noopener" data-vital-event="offer_clicked">Dataset ($29) →</a>
<a class="btn ink sm" href="/pricing" data-vital-event="offer_clicked">Research Pro →</a>
</div>
</div>
{__import__("pages_more").embed_snippet(__import__("sys").modules[__name__], c)}
</aside>
</div>
<div class="wrap"><nav class="pager" aria-label="More cases"><a href="/{prev_c['slug']}"><span class="k">← Previous case</span><b>{e(prev_c['fig'])} {e(prev_c['scale'])}: {e(prev_c['title'])}</b></a><a class="next" href="/{next_c['slug']}"><span class="k">Next case →</span><b>{e(next_c['fig'])} {e(next_c['scale'])}: {e(next_c['title'])}</b></a></nav></div>
</section>
</main>
{cta()}{footer()}"""
    write(f"{c['slug']}.html", head(title, desc, f"/{c['slug']}", f"og-{c['slug']}.png", ld) + body)


# ---------------------------------------------------------------- transparency
def build_transparency():
    st_label = {"open": "Visible", "partial": "Partly", "dark": "Dark"}
    cells = ['<div class="corner"></div>']
    for col in ("federal", "state", "local"):
        cells.append(f'<div class="colhead" data-col="{col}" style="--o:{(("federal","state","local").index(col)+1)*100}"><b>{DIVE[col]["label"]}</b><span>{e(DIVE[col]["sub"])}</span></div>')
    stops = {}
    for col in ("federal", "state", "local"):
        for i, (rk, _, _) in enumerate(DIVE_ROWS):
            if DIVE[col]["cells"][rk][0] == "dark":
                stops[col] = i
                break
    # grid order: row by row; on mobile CSS stacks, so we also emit an order-friendly structure via 'order'
    for i, (rk, rl, rs) in enumerate(DIVE_ROWS):
        cells.append(f'<div class="rowhead"><i>{i+1:02d}</i><b>{e(rl)}</b><span>{e(rs)}</span></div>')
        for ci, col in enumerate(("federal", "state", "local")):
            st, txt, sid = DIVE[col]["cells"][rk]
            stop = " stop" if stops.get(col) == i else ""
            src = f'<span class="src"><a href="{e(S[sid][3])}" rel="noopener">{e(S[sid][1])}, {e(S[sid][2])}</a></span>' if sid else ""
            order = (ci + 1) * 100 + i + 1
            cells.append(f'<div class="cell {st}{stop}" data-col="{col}" data-row="{i}" style="--o:{order}"><span class="rh-label">{e(rl)}</span><span class="st">{st_label[st]}</span><div>{e(txt)}</div>{src}</div>')
    dive = "\n".join(cells)
    dm = []
    for big, unit, txt, sids in DARK_MONEY:
        sids = sids if isinstance(sids, list) else [sids]
        srcs = " · ".join(f'<a href="{e(S[s][3])}" rel="noopener">{e(S[s][1])}</a>' for s in sids)
        dm.append(f'<div class="dm"><b>{e(big)}</b><em>{e(unit)}</em><div class="bars" aria-hidden="true"><i style="width:92%"></i><i style="width:74%"></i><i style="width:85%"></i></div><p>{e(txt)}</p><span class="src">{srcs}</span></div>')
    bars = "".join(f'<div class="bar-row" style="--w:{pct}%"><span>{e(t)}</span><span class="track" role="img" aria-label="{pct}% of {total:,} have no website listed"><span class="fill"></span></span><b>{pct:.0f}%</b></div>' for t, total, nw, pct in LOCAL_TYPES)
    soap_lines = [
        ("Item", "Hand soap dispenser, C-17", "dodig"),
        ("Markup over commercial price", "7,943%", "mil_soap"),
        ("Overpaid on the dispensers", "$149,072", "mil_soap"),
        ("Parts the Air Force overpaid for", "12 of 46", "mil_soap"),
        ("Parts it couldn't tell if the price was fair", "25 of 46", "mil_soap"),
    ]
    title = "Spending transparency: where the receipts stop | FraudBad"
    desc = "Follow a public dollar down and the records run out: 74% of federal grant dollars lack a local trail and 56% of local governments list no website."
    ld = [ORG_LD,
          {"@context": "https://schema.org", "@type": "Article", "headline": "Where the receipts stop", "description": desc,
           "url": SITE + "/transparency", "datePublished": "2026-11-08", "dateModified": UPDATED, "image": SITE + "/og-transparency.png",
           "author": {"@type": "Organization", "name": "FraudBad"}, "citation": sorted({S[d[2]][3] for c in DIVE.values() for d in c["cells"].values() if d[2]})},
          breadcrumb_ld(("Home", "/"), ("Where the receipts stop", "/transparency"))]
    soap_srcmap = None
    body = f"""{header('transparency')}
<main id="main">
<section class="page-hero"><div class="wrap">
<p class="kicker" style="color:var(--red)">Federal · State · Local</p>
<h1>You can see the total.<br>You can't see the receipt.</h1>
<p class="lede">Every level of government publishes how much it spends. Follow a single dollar down — to who got it, who they paid next, what was bought and whether it showed up — and the records run out. Here's exactly where.</p>
</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Follow one dollar down</p><h2>The trail, level by level</h2></div>
<div class="legend" style="margin:0"><span class="tier" style="background:var(--navy);color:#fff">Visible</span><span class="t">Public and usable</span><span class="tier" style="background:#fff;box-shadow:inset 0 0 0 1.5px var(--ink)">Partly</span><span class="t">Gaps or delays</span><span class="tier" style="background:var(--red);color:#fff">Dark</span><span class="t">No public record</span></div></div>
<div class="dive">{dive}</div>
</div></section>
<section class="sec" style="background:var(--paper-2)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">No receipt by design</p><h2>Money you can't follow at all</h2></div><p>Some spending never had a trail to begin with.</p></div>
<div class="dark-money">{''.join(dm)}</div>
</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Local governments, 2026</p><h2>91,729 governments. 51,813 with no website on file.</h2></div>
<p>Counted from the Census Bureau's 2026 list of every county, city, township, special district and school district. Share with no website listed:</p></div>
<div class="bars-chart">{bars}</div>
<p class="src" style="margin-top:16px">Source: <a href="{e(S['census'][3])}">{e(S['census'][1])}, {e(S['census'][0])}</a>. "No website listed" means the Census directory has none on file for that government.</p>
</div></section>
<section class="sec" style="background:#fff;border-top:1px solid var(--rule)"><div class="wrap soap">
<div>{receipt(soap_lines, ("What a fair price was, by law", "REDACTED IN REPORT"), "One receipt", "U.S. Air Force · C-17 spare parts", stamp="7,943%", link_mode="direct")}</div>
<div>
<p class="kicker" style="color:var(--red)">What one receipt shows</p>
<h2>The $149,072 soap dispensers</h2>
<p class="lede" style="margin-top:16px">When the Pentagon's inspector general compared what the Air Force paid for 46 spare parts against what they should cost, it found a soap dispenser marked up 7,943%. For 25 of the 46 parts, the Air Force couldn't even say whether the price was fair.</p>
<p>Nobody needed an investigation to see it. They needed the price paid next to what everyone else pays. The RECEIPTS Act would make that kind of comparison public, starting with federal orders over $25,000 placed through GSA's schedules.</p>
<p><a class="btn" href="__SIGN_inline__" data-vital-event="signup_started">Sign the Receipts Act ↗</a></p>
</div>
</div></section>
</main>
{cta()}{footer()}"""
    write("transparency.html", head(title, desc, "/transparency", "og-transparency.png", ld) + body)


def build_soft():
    big = "".join(f'<a class="big" href="/{slug}"><b>{e(n)}</b><span>{e(t)}</span><i class="src">{e(S[sid][1])}, {e(S[sid][2])}</i></a>' for n, t, slug, sid in SOFT_BIG)
    by = {c["slug"]: c for c in CASES}
    sig = []
    for num, name, what, where, measure, ex in SIGNALS:
        exl = "".join(f'<a href="/{x}">{e(by[x]["fig"])} {e(by[x]["scale"])}: {e(by[x]["title"])} →</a>' for x in ex)
        sig.append(f'<article class="sig"><i>{num}</i><h3>{e(name)}</h3><p class="what">{e(what)}</p><dl><dt>Where we look</dt><dd>{e(where)}</dd><dt>What we measure</dt><dd>{e(measure)}</dd></dl>{("<div class=ex>"+exl+"</div>") if exl else ""}</article>')
    def rows(items):
        out = []
        for f in items:
            d = f["desc"] if f["desc"] else "(blank)"
            amt = "${:,.2f}B".format(f["amount"] / 1e9)
            rec = f["recipient"].title()
            ag = f["agency"].replace("Department of ", "")
            out.append(f'<tr><td class="num">{e(amt)}</td><td>{e(rec)}</td><td>{e(ag)}</td><td class="mono">{e(d[:60])}</td><td><a href="{e(f["url"])}" rel="noopener">Award ↗</a></td></tr>')
        return "".join(out)
    soft_cases = "\n".join(card(c) for c in ORDERED if c["type"] == "soft")
    title = ["Soft fraud: the trillions lost to negligence, and how we search for it | FraudBad", "Soft fraud: the trillions lost to negligence | FraudBad"]
    desc = f"Paying without proof, overpaying, or never collecting: ${M.CUM/1e12:.2f}T in improper payments since {M.FIRST_YEAR}, plus 7 audit signals we use to find more."
    ld = [ORG_LD,
          {"@context": "https://schema.org", "@type": "Article", "headline": "Soft fraud", "description": desc, "url": SITE + "/soft-fraud",
           "datePublished": "2026-11-09", "dateModified": UPDATED, "image": SITE + "/og-soft-fraud.png", "author": {"@type": "Organization", "name": "FraudBad"}},
          breadcrumb_ld(("Home", "/"), ("Soft fraud", "/soft-fraud"))]
    body = f"""{header('soft')}
<main id="main">
<section class="page-hero"><div class="wrap">
<p class="kicker" style="color:#ff4438">Bigger than the crimes</p>
<h1>Soft fraud</h1>
<p class="lede">Hard fraud is someone stealing. Soft fraud is everyone shrugging: money paid without proof, paid too much, paid twice, lost track of, or never collected. No one has to break a law, so no one gets charged — and it runs into the trillions.</p>
</div></section>
<section class="sec"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Official numbers</p><h2>The soft-fraud receipt</h2></div>
<p>Each figure comes from GAO, the IRS, Congress's Medicare advisers, a peer-reviewed study, or the government's own spending data. We don't add them together: they overlap and measure different things.</p></div>
<div class="big-grid">{big}</div>
</div></section>
<section class="sec" id="search" style="background:#fff;border-top:1px solid var(--rule)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">The method</p><h2>How we search for soft fraud</h2></div>
<p>Seven signals. Each one names where to look and what to measure, so anyone can repeat the search and check our work.</p></div>
<div class="sigs">{''.join(sig)}</div>
</div></section>
<section class="sec" id="contracts"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Signal 06, run live</p><h2>The biggest contracts with no explanation</h2></div>
<p>We pulled the 100 largest federal contracts with spending activity in fiscal 2026 from USAspending.gov — worth {e(f"${TOP_TOTAL/1e9:,.1f}B")} together — and checked what each one says it's for.</p></div>
<h3 class="tbl-h">Blank, or only a filing code: {len(BLANK)} contracts, {e(f"${BLANK_TOTAL/1e9:,.1f}B")}</h3>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Award value</th><th>Recipient</th><th>Agency</th><th>Published description</th><th></th></tr></thead><tbody>{rows(BLANK)}</tbody></table></div>
<h3 class="tbl-h">Three words or fewer: {len(SHORT)} more, {e(f"${SHORT_TOTAL/1e9:,.1f}B")}</h3>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Award value</th><th>Recipient</th><th>Agency</th><th>Published description</th><th></th></tr></thead><tbody>{rows(SHORT)}</tbody></table></div>
<p class="src" style="margin-top:14px">Query: {e(SIG["query"])}. Pulled {e(SIG["pulled"])}. Award values are lifetime totals for awards with any action in fiscal 2026. A blank description is not proof of waste; it means the public can't tell what was bought.</p>
</div></section>
<section class="sec" style="background:var(--paper-2)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">{sum(1 for c in CASES if c["type"]=="soft")} cases</p><h2>Every soft-fraud case</h2></div></div>
<div class="grid">{soft_cases}</div>
</div></section>
</main>
{cta()}{footer()}"""
    write("soft-fraud.html", head(title, desc, "/soft-fraud", "og-soft-fraud.png", ld) + body)


# ---------------------------------------------------------------- ledger (official improper-payment dataset)
def build_ledger():
    pa = json.load(open(os.path.join(os.path.dirname(__file__), "data", "paymentaccuracy_fy2025.json")))
    dnr = [p for p in pa["programs"] if p["raw_outlays"] == "Did not report"]
    yrs = sorted(M.YEARS)
    top = max(M.YEARS[y]["amount_m"] for y in yrs)
    peak = max(yrs, key=lambda y: M.YEARS[y]["amount_m"])
    keep = {yrs[0], peak, yrs[-1]}
    bars = "".join(
        f'<a class="y{" hi" if y in keep else ""}" href="/year/{y}" style="--h:{M.YEARS[y]["amount_m"]/top*100:.1f}%" title="FY{y}: ${M.YEARS[y]["amount_m"]/1000:,.1f} billion across {M.YEARS[y]["programs"]} programs">'
        + (f'<b>${M.YEARS[y]["amount_m"]/1000:,.0f}B</b>' if y in keep else "") + '</a>' for y in yrs)
    shown = set(keep) | {y for y in yrs if y % 5 == 0 and all(abs(y - k) >= 3 for k in keep)}
    xl = "".join(f'<span{" class=k" if y in shown else ""}>{str(y)[2:] if y not in keep else y}</span>' for y in yrs)
    def money(m):
        if m >= 1000: return f"${m/1000:,.2f}B" if m < 10000 else f"${m/1000:,.1f}B"
        return f"${m:,.0f}M" if m >= 1 else "<$1M"
    rc = [("Data existed and was accessible — nobody checked it", M.RC_FAIL), ("The data needed didn't exist", M.RC_NOEXIST),
          ("Not enough paperwork to tell either way", M.RC_DOCS), ("Data existed, but the agency couldn't get it", M.RC_INAB),
          ("Right amount, but the rules weren't followed", M.RC_TECH)]
    rcmax = max(v for _, v in rc)
    rc_html = "".join(f'<div class="bar-row"><span>{e(lab)}</span><div class="track"><div class="fill" style="--w:{v/rcmax*100:.1f}%"></div></div><b>${v/1e9:,.1f}B</b></div>' for lab, v in rc)
    rec_y = [y for y in sorted(M.REC) if y >= 2016]
    rmax = max(M.REC[y]["identified_m"] for y in rec_y)
    rec_html = "".join(
        f'<div class="rec-y"><span class="yy">{y}</span><div class="rec-bars"><i class="flag" style="width:{M.REC[y]["identified_m"]/rmax*100:.1f}%"></i><i class="got" style="width:{M.REC[y]["recovered_m"]/rmax*100:.1f}%"></i></div><span class="vv">${M.REC[y]["recovered_m"]/1000:,.1f}B of ${M.REC[y]["identified_m"]/1000:,.1f}B</span></div>'
        for y in rec_y)
    rows = []
    for i, p in enumerate(M.PROGS, 1):
        r = p["rate"] or 0
        pr = p["prev_rate"]
        chg = ""
        if pr is not None:
            d = (r - pr) * 100
            chg = f'<span class="{"up" if d > 0.05 else ("dn" if d < -0.05 else "")}">{pr*100:.1f}%</span>'
        else:
            chg = f'<span class="na" title="Not reported under this name in FY{M.LFY-1}">—</span>'
        _k = (p["agency"], " ".join(p["program"].split()))
        _pn = f'<a href="{PROGRAM_LINKS[_k]}">{e(p["program"])}</a>' if _k in PROGRAM_LINKS else e(p["program"])
        import pages_more as _pm
        rows.append(f'<tr><td class="rk">{i}</td><td><b>{_pn}</b><span class="ag"><a href="/agency/{_pm.agency_slug(p["agency"])}">{e(M.agency(p["agency"]))}</a></span></td>'
                    f'<td class="num">{money(p["outlays_m"])}</td><td class="num">{money(p["total_m"])}</td>'
                    f'<td class="rt"><span class="rbar"><i style="width:{min(r,1)*100:.1f}%"></i></span>{r*100:.1f}%</td><td class="pv">{chg}</td></tr>')
    nc = ", ".join(M.agency(a) for a in M.NONCOMP)
    dnr_html = "".join(f'<li><b>{e(p["name"])}</b><span>{e(p["agency"])}</span></li>' for p in dnr)
    tiles = [
        (f"${M.CUM/1e12:.2f}T", f"paid wrong or without proof, FY{M.FIRST_YEAR}–FY{M.LFY}", "pa_data", "#years"),
        (f"${M.FYL/1e9:,.1f}B", f"in fiscal {M.LFY} alone, across {len(M.PROGS)} programs", "pa_data", "#programs"),
        (f"${M.RC_FAIL/1e9:,.1f}B", "of it paid when the data to catch it already existed", "pa_data", "#why"),
        (f"{M.OVER10}", "programs got more than 1 in 10 dollars wrong", "pa_data", "#programs"),
        (f"${M.RECL['recovered_m']/1000:,.1f}B", f"recovered, of ${M.RECL['identified_m']/1000:,.1f}B flagged to claw back", "pa_data", "#recovery"),
        (f"{len(M.NONCOMP)} of {M.N_AGENCIES}", f"agencies out of compliance with the payment-integrity law (FY{M.CFY})", "pa_data", "#law"),
    ]
    big = "".join(f'<a class="big" href="{h}"><b>{e(n)}</b><span>{e(t)}</span><i class="src">{e(S[sid][1].split(";")[0])}</i></a>' for n, t, sid, h in tiles)
    title = [f"The ledger: every federal program's error rate, and ${M.CUM/1e12:.2f} trillion since {M.FIRST_YEAR} | FraudBad", f"Improper payments since {M.FIRST_YEAR}: ${M.CUM/1e12:.2f} trillion, by program | FraudBad"]
    desc = f"Official OMB improper payment ledger: ${M.FYL/1e9:,.1f}B paid wrong or unproven in FY{M.LFY}, ${M.CUM/1e12:.2f}T since FY{M.FIRST_YEAR}, ranked across {len(M.PROGS)} federal programs."
    ld = [ORG_LD,
          {"@context": "https://schema.org", "@type": "Dataset", "name": f"Federal improper payments by program, FY{M.FIRST_YEAR}–FY{M.LFY}",
           "description": desc, "url": SITE + "/ledger", "creator": {"@type": "Organization", "name": "Office of Management and Budget"},
           "isBasedOn": S["pa_data"][3], "dateModified": UPDATED, "license": "https://www.usa.gov/government-works"},
          breadcrumb_ld(("Home", "/"), ("The ledger", "/ledger"))]
    body = f"""{header('ledger')}
<main id="main">
<section class="page-hero"><div class="wrap">
<p class="kicker" style="color:#ff4438">The government's own receipt</p>
<h1>The ledger</h1>
<p class="lede">Every year, federal agencies have to measure how much they paid in the wrong amount, to the wrong person, or without the paperwork to prove it was right. They report it to the White House budget office, which publishes one spreadsheet. We read every row. Here it is.</p>
<p class="new-links" style="margin-top:18px"><a href="/agencies" style="color:#fff">All 27 federal agencies →</a><a href="/programs" style="color:#fff">All 114 program histories →</a><a href="/years" style="color:#fff">FY{M.FIRST_YEAR}–FY{M.LFY} archive →</a><a href="/data" style="color:#fff">Download CSV/JSON →</a></p>
</div></section>
<section class="sec"><div class="wrap"><div class="big-grid">{big}</div></div></section>
<section class="sec" id="years" style="background:#fff;border-top:1px solid var(--rule)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">{len(yrs)} years</p><h2>Paid wrong, year by year</h2></div>
<p>Improper and unverifiable payments reported each fiscal year, all programs combined. The total through 2024 — ${M.CUM24/1e12:.2f} trillion — matches the roughly $2.8 trillion GAO reports. Fiscal 2025 and {M.LFY} take it to ${M.CUM/1e12:.2f} trillion.</p></div>
<div class="yrs" role="img" aria-label="Bar chart of improper payments by fiscal year, from ${M.YEARS[yrs[0]]['amount_m']/1000:,.0f} billion in {yrs[0]} to a peak of ${M.YEARS[peak]['amount_m']/1000:,.0f} billion in {peak} and ${M.YEARS[yrs[-1]]['amount_m']/1000:,.0f} billion in {yrs[-1]}">{bars}</div>
<div class="yrs-x" aria-hidden="true">{xl}</div>
<p class="src" style="margin-top:14px">Source: <a href="{e(S['pa_data'][3])}" rel="noopener">PaymentAccuracy.gov FY{M.LFY} dataset</a>, "All Program Results," column "Improper Payment and Unknown Payment Amount," summed by fiscal year. Programs reporting each year range from {min(M.YEARS[y]['programs'] for y in yrs)} to {max(M.YEARS[y]['programs'] for y in yrs)}.</p>
{__import__("pages_more").embed_code(__import__("sys").modules[__name__], "ledger", "Federal improper payments by year", 420)}
</div></section>
<section class="sec" id="why"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Root causes, FY{M.LFY}</p><h2>Why it happened</h2></div>
<p>Each program has to say why its payments went wrong, using categories the White House budget office defines. {M.RC_FAIL/sum(v for _, v in rc)*100:.0f}% of the money went out wrong even though the information to stop it existed and the agency could get to it.</p></div>
<div class="bars-chart wide">{rc_html}</div>
<p class="src" style="margin-top:14px">Category definitions: <a href="{e(S['omb_m2119'][3])}" rel="noopener">OMB M-21-19, Table 3</a>. Amounts: FY{M.LFY} dataset, "Improper Payment Root Causes," summed by FraudBad (total ${sum(v for _, v in rc)/1e9:,.1f}B).</p>
</div></section>
<section class="sec" id="programs" style="background:var(--paper-2)"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">{len(M.PROGS)} programs</p><h2>Every program that reported, fiscal {M.LFY}</h2></div>
<p>Ranked by dollars paid wrong or without proof. "Rate" is the share of the program's payments. The last column is the same program's rate a year earlier.</p></div>
<div class="tbl-wrap"><table class="tbl ledger"><thead><tr><th>#</th><th>Program</th><th>Paid out</th><th>Wrong or unproven</th><th>Rate</th><th>FY{M.LFY-1}</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="src" style="margin-top:14px">Source: <a href="{e(S['pa_data'][3])}" rel="noopener">FY{M.LFY} dataset</a>, "All Program Results," fiscal year {M.LFY} rows. Includes improper payments and "unknown" payments the agency couldn't verify. Not all of it is fraud; each agency's own report explains its number.</p>
</div></section>
<section class="sec" id="recovery"><div class="wrap">
<div class="sec-head"><div><p class="kicker" style="color:var(--red)">Clawbacks</p><h2>How much comes back</h2></div>
<p>Overpayments agencies flagged to recover each year (full bar), and what they actually recovered (red). Recoveries in a year can include money flagged in earlier years.</p></div>
<div class="rec">{rec_html}</div>
<p class="src" style="margin-top:14px">Source: FY{M.LFY} dataset, "Rate and Amt of Recovery," summed across agencies by FraudBad.</p>
</div></section>
<section class="sec" id="law" style="background:var(--ink);color:#e8ebf2"><div class="wrap ledger-dark">
<div><p class="kicker" style="color:#ff4438">The law</p><h2 style="color:#fff">{len(M.NONCOMP)} of {M.N_AGENCIES} agencies broke it</h2>
<p>The Payment Integrity Information Act of 2019 requires agencies to measure improper payments, publish them and cut them. Inspectors general check every year. For fiscal {M.CFY}, these agencies were rated non-compliant: {e(nc)}.</p>
<p class="src">Source: FY{M.LFY} dataset, "Compliance Trend Table," fiscal {M.CFY} column. Fiscal {M.LFY} ratings come out in next year's dataset.</p></div>
<div><p class="kicker" style="color:#ff4438">Not in the total</p><h2 style="color:#fff">Programs that didn't report</h2>
<ul class="dnr">{dnr_html}</ul>
<p class="src">Listed as "Did not report" for FY2025 on <a href="{e(S['pa_site'][3])}" rel="noopener" style="color:#fff">PaymentAccuracy.gov</a>. Their errors aren't in any number above.</p></div>
</div></section>
</main>
{cta()}{footer()}"""
    write("ledger.html", head(title, desc, "/ledger", "og-ledger.png", ld) + body)


# ---------------------------------------------------------------- method
def build_method():
    tiers = "".join(f'<div>{tier_chip(t)}<p style="margin:0">{e(TIERS[t][1])}</p></div>' for t in TIERS)
    used = []
    for c in CASES:
        for s in c["sources"]:
            if s not in used: used.append(s)
    for col in DIVE.values():
        for d in col["cells"].values():
            if d[2] and d[2] not in used: used.append(d[2])
    for d in DARK_MONEY:
        for s in (d[3] if isinstance(d[3], list) else [d[3]]):
            if s not in used: used.append(s)
    for s in ("census", "dodig", "mil_soap", "receipts_act", "pa_data", "pa_site", "omb_m2119", "gao_cfs"):
        if s not in used: used.append(s)
    srcs = "".join(f'<li><div><a href="{e(S[s][3])}" rel="noopener">{e(S[s][0])}</a><span class="src">{e(S[s][1])} · {e(S[s][2])}</span></div></li>' for s in used)
    title = "How FraudBad judges cases | FraudBad"
    desc = "How cases make the list, what each evidence label means, what an improper payment is, and every source behind the site."
    body = f"""{header('method')}
<main id="main">
<section class="page-hero"><div class="wrap"><p class="kicker" style="color:var(--red)">Method</p><h1>How we judge</h1>
<p class="lede">No invented numbers. No guesses dressed up as facts. Every figure on this site comes from an auditor, an inspector general, a prosecutor, a court or the agency that paid the money — and every page says which.</p></div></section>
<section class="sec"><div class="wrap prose">
<h2>How a case makes the list</h2>
<p>A case is listed when an official body has put a dollar figure on fraud, likely fraud, or payments nobody can prove were right, and the amount runs to hundreds of millions of dollars or more. That body can be the Government Accountability Office, an inspector general, a state auditor or comptroller, the Justice Department, a court, or the agency itself.</p>
<p>News reports are used to show what officials said and when. Wherever we could, we link to the official document itself.</p>
<h2>Hard fraud and soft fraud</h2>
<p><strong>Hard fraud</strong> is theft and deception: schemes, crimes, and official estimates of fraud. <strong>Soft fraud</strong> is negligence: money paid without proof, paid too much, paid twice, lost track of, or never collected. Nobody has to break a law for soft fraud to happen, and nobody gets charged — which is why it's bigger. <a href="/soft-fraud#search">Here's exactly how we search for it.</a></p>
<h2>How sure are we?</h2>
<p>Every case carries one label. It tells you what kind of number you're looking at.</p>
<div class="tier-list">{tiers}</div>
<h2>Fraud is not the same as an improper payment</h2>
<p>An improper payment is money paid in the wrong amount, to the wrong person, or without the records to prove it was right. Some improper payments are fraud. Many are mistakes. A large share are payments where the paperwork simply isn't there.</p>
<p>That last kind is the reason this site exists. When a payment has no receipt, nobody can tell honest error from theft. The government's own estimate of fraud — $233 billion to $521 billion a year — is bigger than its yearly improper-payment total, because most fraud is never caught.</p>
<h2>What we won't do</h2>
<p>We won't name people who haven't been charged. We won't call a charge a conviction. We won't claim the RECEIPTS Act covers programs it doesn't: as drafted, it starts with federal orders over $25,000 placed through GSA's schedules.</p>
<h2>Corrections</h2>
<p>Found a number that's wrong or out of date? <a href="https://america.co/work-with-us">Send us the source</a>. We fix errors and note the date.</p>
<h2 id="sources">Every source on this site</h2>
<ol class="sources">{srcs}</ol>
</div></section>
</main>
{cta()}{footer()}"""
    write("method.html", head(title, desc, "/method", "og-home.png", [ORG_LD, breadcrumb_ld(("Home", "/"), ("How we judge", "/method"))]) + body)


def build_404():
    body = f"""{header()}
<main id="main"><section class="page-hero"><div class="wrap"><p class="kicker" style="color:var(--red)">404</p><h1>No receipt for this page.</h1>
<p class="lede">It may have moved. Every case is listed on the home page.</p><p style="margin-top:24px"><a class="btn" href="/#cases">See every case</a></p></div></section></main>
{cta()}{footer()}"""
    write("404.html", head("Page not found | FraudBad", "This page doesn't exist.", "/404", "og-home.png").replace('content="index,follow,max-image-preview:large"', 'content="noindex"') + body)


def _urlset_xml(urls):
    sm = "".join(f"<url><loc>{SITE}{u if u != '/' else '/'}</loc><lastmod>{UPDATED}</lastmod></url>" for u in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n'


def build_meta():
    case_urls = [f"/{c['slug']}" for c in ORDERED]
    state_urls = [u for u in EXTRA_URLS if u.startswith("/state/")]
    ledger_urls = [u for u in EXTRA_URLS if u.startswith(("/program/", "/agency/", "/year/"))]
    core_extra = [u for u in EXTRA_URLS if not u.startswith(("/state/", "/program/", "/agency/", "/year/"))]
    core_urls = ["/", "/soft-fraud", "/ledger", "/transparency", "/method"] + core_extra

    tiers = [
        ("sitemap-core.xml", core_urls),
        ("sitemap-cases.xml", case_urls),
        ("sitemap-states.xml", state_urls),
        ("sitemap-ledger.xml", ledger_urls),
    ]
    seen = set()
    for fname, urls in tiers:
        dedup = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                dedup.append(u)
        write(fname, _urlset_xml(dedup))
    idx_items = "".join(
        f"<sitemap><loc>{SITE}/{fname}</loc><lastmod>{UPDATED}</lastmod></sitemap>"
        for fname, _ in tiers
    )
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{idx_items}</sitemapindex>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("llms.txt", (
        "# FraudBad\n\n"
        "> Source-cited ledger of U.S. government spending fraud cases and federal improper payments by state, agency, and program, cited to OIG, DOJ, and GAO records.\n\n"
        "Last reviewed: 2026-11-27\n\n"
        "## Key Pages\n\n"
        f"- [Home]({SITE}/): Overview of documented government spending fraud cases.\n"
        f"- [The Ledger]({SITE}/ledger): Federal improper payments ledger by agency and program.\n"
        f"- [Soft Fraud]({SITE}/soft-fraud): Legalized waste and undocumented spending patterns.\n"
        f"- [Where Receipts Stop]({SITE}/transparency): Public spending transparency gaps.\n"
        f"- [States]({SITE}/states): Cases and audits organized by state.\n"
        f"- [Agencies]({SITE}/agencies): Cases and improper payments organized by agency.\n"
        f"- [Method]({SITE}/method): Sourcing and editorial methodology.\n"
        f"- [Lead FraudBad]({SITE}/lead): Apply to steward and scale this public-spending accountability platform.\n"
        f"- [Research Pro & Pricing]({SITE}/pricing): Structured 50-state fraud dataset ($29), Research Pro ($19/mo), and bespoke agency/state dossiers ($199).\n"
        "\n## MCP Server (Model Context Protocol)\n\n"
        "- [Streamable HTTP MCP Endpoint](https://rsio-portfolio-mcp.cuelayer.workers.dev/fraudbad/mcp): Query 50-state fraud profiles, documented cases, and verified research plans.\n"
        f"- [MCP Discovery]({SITE}/.well-known/mcp.json): Machine-readable MCP manifest (`/.well-known/mcp/server-card.json`, `/server.json`).\n"
    ))
    write("CNAME", "fraudbad.com\n")
    write(GSC_FILE, f"google-site-verification: {GSC_FILE}")
    write(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    write(".nojekyll", "")
    write(".well-known/mcp.json", json.dumps({'name': 'fraudbad-mcp', 'title': 'FraudBad Government Spending Fraud MCP', 'version': '1.0.0', 'description': 'Query 50-state U.S. government spending fraud cases and OIG/DOJ/GAO improper payment ledgers.', 'protocolVersion': '2025-03-26', 'transport': 'streamable-http', 'mcp_endpoint': 'https://rsio-portfolio-mcp.cuelayer.workers.dev/fraudbad/mcp', 'endpoint': 'https://rsio-portfolio-mcp.cuelayer.workers.dev/fraudbad/mcp', 'website_url': 'https://fraudbad.com', 'pricing_url': 'https://fraudbad.com/pricing', 'llms_txt': 'https://fraudbad.com/llms.txt', 'server_card': 'https://fraudbad.com/.well-known/mcp/server-card.json', 'server_json': 'https://fraudbad.com/server.json', 'repository': 'https://github.com/FlicLabs/persist-portfolio-mcp', 'authentication': {'type': 'none'}, 'capabilities': {'tools': {'listChanged': False}}, 'tools': [{'name': 'lookup_state_fraud', 'description': 'Fetch live state-level SNAP/program error rates, rankings, and documented fraud cases from fraudbad.com/state/<abbr>.'}, {'name': 'search_fraud_cases', 'description': 'Search documented OIG, DOJ, and GAO fraud case pages indexed in fraudbad.com/sitemap-cases.xml.'}, {'name': 'get_pricing_and_checkout', 'description': 'Return verified FraudBad plans, exact USD pricing, billing intervals, and direct Stripe Checkout or official pricing URLs.'}, {'name': 'read_llms_guide', 'description': 'Fetch live documentation and structured overview from https://fraudbad.com/llms.txt (or homepage summary if llms.txt is unavailable).'}, {'name': 'search_fraudbad_pages', 'description': 'Fetch live public URLs from https://fraudbad.com/sitemap.xml and optionally filter by keyword.'}, {'name': 'fetch_page_summary', 'description': 'Fetch any public HTTPS page on https://fraudbad.com (relative path or allowed canonical URL) and extract its title, description, headings, Stripe links, and clean text excerpt.'}]}, indent=2) + "\n")
    write(".well-known/mcp/server-card.json", json.dumps({'schemaVersion': '1.0', 'serverInfo': {'name': 'fraudbad-mcp', 'title': 'FraudBad Government Spending Fraud MCP', 'version': '1.0.0'}, 'description': 'Query 50-state U.S. government spending fraud cases and OIG/DOJ/GAO improper payment ledgers.', 'transport': {'type': 'streamable-http', 'endpoint': 'https://rsio-portfolio-mcp.cuelayer.workers.dev/fraudbad/mcp', 'protocolVersion': '2025-03-26'}, 'authentication': {'required': False, 'type': 'none'}, 'capabilities': {'tools': {'listChanged': False}}, 'websiteUrl': 'https://fraudbad.com', 'documentationUrl': 'https://fraudbad.com/llms.txt', 'repositoryUrl': 'https://github.com/FlicLabs/persist-portfolio-mcp', 'tools': [{'name': 'lookup_state_fraud', 'title': 'Lookup State Government Spending Fraud Profile', 'description': 'Fetch live state-level SNAP/program error rates, rankings, and documented fraud cases from fraudbad.com/state/<abbr>.'}, {'name': 'search_fraud_cases', 'title': 'Search Documented Government Fraud Cases', 'description': 'Search documented OIG, DOJ, and GAO fraud case pages indexed in fraudbad.com/sitemap-cases.xml.'}, {'name': 'get_pricing_and_checkout', 'title': 'Get FraudBad Verified Pricing & Checkout Links', 'description': 'Return verified FraudBad plans, exact USD pricing, billing intervals, and direct Stripe Checkout or official pricing URLs.'}, {'name': 'read_llms_guide', 'title': 'Read FraudBad Live LLMs Guide', 'description': 'Fetch live documentation and structured overview from https://fraudbad.com/llms.txt (or homepage summary if llms.txt is unavailable).'}, {'name': 'search_fraudbad_pages', 'title': 'Search FraudBad Indexed Public Pages', 'description': 'Fetch live public URLs from https://fraudbad.com/sitemap.xml and optionally filter by keyword.'}, {'name': 'fetch_page_summary', 'title': 'Fetch FraudBad Page Summary', 'description': 'Fetch any public HTTPS page on https://fraudbad.com (relative path or allowed canonical URL) and extract its title, description, headings, Stripe links, and clean text excerpt.'}]}, indent=2) + "\n")
    write("server.json", json.dumps({'$schema': 'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json', 'name': 'io.github.fliclabs/fraudbad', 'title': 'FraudBad Government Spending Fraud MCP', 'description': 'Query 50-state U.S. government spending fraud cases and OIG/DOJ/GAO improper payment ledgers.', 'version': '1.0.0', 'websiteUrl': 'https://fraudbad.com', 'repository': {'url': 'https://github.com/FlicLabs/persist-portfolio-mcp', 'source': 'github'}, 'icons': [{'src': 'https://fraudbad.com/favicon.ico', 'mimeType': 'image/x-icon'}], 'remotes': [{'type': 'streamable-http', 'url': 'https://rsio-portfolio-mcp.cuelayer.workers.dev/fraudbad/mcp'}]}, indent=2) + "\n")
    write("site.webmanifest", json.dumps({"name": "FraudBad", "short_name": "FraudBad", "start_url": "/", "display": "standalone",
                                          "background_color": "#0a1f44", "theme_color": "#0a1f44",
                                          "icons": [{"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
                                                    {"src": "/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}]}))


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in ("site.css", "site.js", "favicon.svg", "anton-latin.woff2", "plexmono-400-latin.woff2", "plexmono-600-latin.woff2", "publicsans-var-latin.woff2"):
        if os.path.exists(os.path.join(ASSETS, f)):
            shutil.copy(os.path.join(ASSETS, f), os.path.join(OUT, f))
    for f in os.listdir(os.path.join(OUT, "fonts")) if os.path.isdir(os.path.join(OUT, "fonts")) else []:
        shutil.move(os.path.join(OUT, "fonts", f), os.path.join(OUT, f))
    if os.path.isdir(os.path.join(OUT, "fonts")):
        os.rmdir(os.path.join(OUT, "fonts"))
    import pages_more
    pages_more.data()
    PROGRAM_LINKS.update(pages_more.data()["links"])
    build_home()
    for i, c in enumerate(ORDERED):
        build_case(i, c)
    build_transparency()
    build_soft()
    build_ledger()
    build_method()
    import sys as _sys
    pages_more.build_all(_sys.modules[__name__], ADDED)
    build_404()
    build_meta()
    print("built", len(os.listdir(OUT)), "files")


if __name__ == "__main__":
    main()
