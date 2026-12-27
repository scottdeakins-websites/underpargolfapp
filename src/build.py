#!/usr/bin/env python3
"""Builds the Under Par Performance Golf static site into ../public.

Run:  python3 src/build.py
Content lives in src/content (Markdown with YAML front matter).
To change where every "Start" button goes, edit SIGNUP_URL below.
"""
import datetime, hashlib, html, json, pathlib, re, shutil
import markdown, yaml

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT.parent / "public"
SITE = "https://underpargolfapp.com"

# ---- Sign-up link (placeholder until the Mighty Forms sign-up page URL is ready) ----
SIGNUP_URL = "/pages/join-the-under-par-team-standard-monthly"
SIGNUP_HOOK = "https://hooks.zapier.com/hooks/catch/14135922/GR2gIjxFGDGVsGBn/"
PDF_HOOK = "https://hooks.zapier.com/hooks/catch/14135922/PzyL7RNFUaAvTMd/"
WAITLIST_HOOK = "https://hooks.zapier.com/hooks/catch/14135922/kTnxdywUZHkrCRNx/"
STRIPE_MONTHLY = "https://buy.stripe.com/fZudR8dti6jKfDRcb96Na1j"
STRIPE_ANNUAL = "https://buy.stripe.com/fZu4gyblabE477lejh6Na1k"
MONTHLY_URL = "/pages/join-the-under-par-team-standard-monthly"
ANNUAL_URL = "/pages/join-the-under-par-team-standard-annually"
PRICE = 49
ANNUAL_PRICE = 490
ANNUAL_SAVE = PRICE * 12 - ANNUAL_PRICE  # never word this as "2 months free": a buyer took it for a trial
FULL_PRICE = 199
WAITLIST = "/pages/wait-list"
JOIN = "/pages/join-today"

CATEGORIES = {
    "the-blog": ("Practice", "Practice sessions and plans you can take straight to the range."),
    "full-swing-guide-from-scratch-golf": ("Full Swing", "Setup, ball flight and swing changes, explained plainly."),
    "short-game-improvement-guide": ("Short Game", "Chipping, pitching and bunker work that saves par."),
    "scratch-golfs-guide-to-putting": ("Putting", "Speed control, start line and putting games."),
    "playing-strategies-for-golfers": ("Strategy", "Course management: smarter targets, fewer big numbers."),
    "mindset": ("Mental Game", "Routines and habits that hold up under pressure."),
    "fitness-for-golfers": ("Fitness", "Strength and mobility for a faster, healthier swing."),
    "daily-mindset-2": ("Daily Mindset", "Short daily thoughts to keep your head in the game."),
    "golf-content": ("Features", "Podcasts, books and features from the Under Par team."),
}

NAV = [("Training", "/pages/resources"), ("Practice Plans", "/pages/sample-practice-plan"),
       ("Players", "/pages/player-testimonials"), ("Coaches", "/pages/coaches"), ("Blog", "/pages/blog")]

# Media still hosted on the Shopify store's CDN (move into the repo before closing Shopify)
SHOP = "/assets/img/"
ART = "/assets/img/"

def og_url(img):
    """Absolute JPG share-image URL (social sites handle JPG best)."""
    stem = img.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    return f"{SITE}/assets/og/{stem}.jpg"
LOGO_IMG = (f'<img class="logo" src="{SHOP}logo-360.webp" '
            'alt="Under Par Performance Golf" width="180" height="46">')

# Every old Shopify blog URL (68). Ones not migrated yet redirect to their category hub.
OLD_POSTS = """the-blog/top-5-indoor-training-tools-for-your-christmas-list
mindset/setting-your-annual-golf-goals-the-do-s-and-don-ts
the-blog/how-to-introduce-a-kid-to-golf
the-blog/what-you-can-learn-from-a-pros-practice-routine
the-blog/learning-from-ben-hogans-practice-approach
mindset/work-ethic-a-common-character-trait-of-the-goats
mindset/jack-nicklaus-on-hard-work
mindset/bob-rotellas-guide-to-a-golfing-mindset
scratch-golfs-guide-to-putting/using-a-line-on-the-golf-ball-to-line-up-putts
playing-strategies-for-golfers/effectively-using-a-golf-range-finder
full-swing-guide-from-scratch-golf/practice-session-to-help-improve-your-club-head-control
full-swing-guide-from-scratch-golf/practice-session-to-dial-in-your-accuracy
playing-strategies-for-golfers/hit-more-drivers-off-the-tee-to-go-low
full-swing-guide-from-scratch-golf/improving-your-wedge-play-to-lower-your-golf-scores
mindset/3-things-to-focus-on-to-build-a-positive-mindset-for-your-next-round
mindset/bobby-jones-work-and-suffer-and-wait-for-fate
scratch-golfs-guide-to-putting/putting-practice-session-for-you-to-try-out
short-game-improvement-guide/short-game-practice-session-to-help-you-save-par
short-game-improvement-guide/getting-it-up-and-down-to-lower-your-scores
short-game-improvement-guide/pressure-cooker-short-game-practice
scratch-golfs-guide-to-putting/holing-putts-a-practice-session-to-help-you-roll-em-in
playing-strategies-for-golfers/a-65-sand-save-rate-would-put-you-at-1-on-the-pga-tour
the-blog/3-ways-to-improve-your-focus-when-practicing
mindset/5-things-i-learned-working-with-a-sports-psychologist
the-blog/watch-out-for-these-signs-that-you-need-a-golf-practice-plan
the-blog/best-1-hour-golf-practice-session
playing-strategies-for-golfers/tracking-golf-stats-a-great-way-to-improve-your-game
playing-strategies-for-golfers/5-ways-to-optimize-your-practice-rounds
golf-content/wicked-smart-golf-play-better-without-swing-changes-5-strategies
mindset/understanding-tigers-pre-shot-routine-how-to-get-in-the-zone
playing-strategies-for-golfers/how-to-manage-your-game-like-a-pga-player
playing-strategies-for-golfers/warmup-session-strategy
mindset/the-post-shot-routine-learning-from-happy-gilmore-and-shooter-mcgavin
scratch-golfs-guide-to-putting/will-zalatoris-good-or-bad-putter
playing-strategies-for-golfers/3-quick-tips-to-optimizing-angles-off-the-tee
mindset/7-ways-to-break-out-of-a-golf-slump
playing-strategies-for-golfers/10-tournament-golf-tips-to-play-your-best-golf-under-pressure
full-swing-guide-from-scratch-golf/master-the-art-of-hitting-absolute-bombs
full-swing-guide-from-scratch-golf/building-a-yardage-guide
full-swing-guide-from-scratch-golf/how-to-manage-wedge-distances-like-a-pro
full-swing-guide-from-scratch-golf/the-art-of-making-swing-changes
the-blog/you-are-wasting-your-time-practicing
playing-strategies-for-golfers/5-keys-to-scoring
playing-strategies-for-golfers/intermediate-target-alignment-get-aligned-correctly-for-every-shot
mindset/why-you-need-to-speed-up-your-pre-shot-routine
mindset/how-to-manage-a-bad-ball-striking-day-on-the-golf-course
short-game-improvement-guide/building-a-pre-shot-routine-for-your-short-game
playing-strategies-for-golfers/how-to-choose-the-right-golf-tournaments-for-your-next-golf-season
the-blog/3-strategies-to-maximize-your-golf-simulator-practice
playing-strategies-for-golfers/why-pga-tour-golfers-turn-to-statisticians-for-a-lower-score
full-swing-guide-from-scratch-golf/the-great-waggle-debate-does-wiggling-your-club-improve-your-golf-game
mindset/4-keys-to-achieving-your-golf-goals
full-swing-guide-from-scratch-golf/3-steps-to-building-a-fairway-finder-off-the-tee
full-swing-guide-from-scratch-golf/the-art-of-hitting-flighted-wedges
the-blog/practice-tip-practice-from-bad-lies
mindset/a-simple-blueprint-for-your-pre-shot-routine
the-blog/sample-practice-session-target-challenge
the-blog/sample-practice-session-landing-zone
the-blog/sample-practice-session-saucy-wedges
the-blog/sample-practice-session-putting-speed-control
fitness-for-golfers/5-muscle-groups-to-focus-on-to-maximize-your-golf-fitness
full-swing-guide-from-scratch-golf/how-to-read-the-data-from-your-golf-launch-monitor
daily-mindset-2/rory-mcilroy-on-the-journey
daily-mindset-2/aristotle-on-excellence
fitness-for-golfers/distance-builder
daily-mindset-2/koepka-on-high-highs-and-low-lows
full-swing-guide-from-scratch-golf/the-fundamentals-of-ball-position
playing-strategies-for-golfers/mastering-the-fade-and-draw-the-basics-for-hitting-different-shot-shapes-in-golf""".split()

LOGO = ('<svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="12.5" '
        'fill="none" stroke="currentColor" stroke-width="2.5"/><path d="M10.5 20V7.5l8.5 3.8-8.5 3.8" fill="none" '
        'stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/></svg>')


def asset(name):
    """CSS/JS URL with a content fingerprint, so browsers can cache it for a year and still get every change."""
    return f"/assets/{name}?v={hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:10]}"


def hero_img(h):
    """Landing page hero: a small crop on phones, full image on desktop."""
    d = "/assets/img/lp/"
    srcset = f'{d}{h["small"]} 540w, {d}{h["src"]} {h["w"]}w' if h.get("small") else f'{d}{h["src"]} {h["w"]}w'
    return (f'<div class="lp-hero-img {h.get("cls", "")}"><picture>'
            f'<source media="(max-width:860px)" srcset="{d}{h["mobile"]}" width="{h["mw"]}" height="{h["mh"]}">'
            f'<img src="{d}{h["src"]}" srcset="{srcset}" sizes="{min(h["w"], 540)}px" alt="{esc(h["alt"])}" '
            f'width="{h["w"]}" height="{h["h"]}" fetchpriority="high"></picture></div>')


def hero_preload(h):
    d = "/assets/img/lp/"
    srcset = f'{d}{h["small"]} 540w, {d}{h["src"]} {h["w"]}w' if h.get("small") else f'{d}{h["src"]} {h["w"]}w'
    return (f'<link rel="preload" as="image" fetchpriority="high" media="(max-width:860px)" href="{d}{h["mobile"]}">\n'
            f'<link rel="preload" as="image" fetchpriority="high" media="(min-width:860.02px)" href="{d}{h["src"]}" imagesrcset="{srcset}" imagesizes="{min(h["w"], 540)}px">\n')


def esc(s):
    return html.escape(str(s), quote=True)


def load(folder):
    items = []
    for f in sorted((ROOT / "content" / folder).glob("*.md")):
        raw = f.read_text()
        _, fm, body = raw.split("---", 2)
        meta = yaml.safe_load(fm)
        meta["html"] = body if meta.get("raw") else markdown.markdown(body, extensions=["tables", "attr_list", "md_in_html"])
        meta["words"] = len(re.sub(r"<[^>]+>", " ", meta["html"]).split())
        items.append(meta)
    return items


def head(title, desc, path, schema, og_type="website", image=None, hero=None):
    url = SITE + (path if path == "/" else path)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Under Par Performance Golf">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_url(image or 'Under_Par_Screen_Shot')}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@UnderParCoach">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/assets/site.webmanifest">
<meta name="theme-color" content="#0C110E">
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/inter-latin-wght-normal.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/barlow-condensed-latin-800-normal.woff2" crossorigin>
{hero_preload(hero) if hero else ""}<link rel="stylesheet" href="{asset("style.css")}">
<script src="{asset("analytics.js")}" defer></script>
<script type="application/ld+json">{json.dumps(schema)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(path, landing=False):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if path.startswith(h) else ""}>{t}</a>' for t, h in NAV)
    # Landing pages keep visitors in one flow: "Join Today" goes to the survey on the page.
    join = '<a class="btn nav-cta" href="#survey" data-pick="monthly">Join Today</a>' if landing else f'<a class="btn nav-cta" href="{JOIN}">Join Today</a>'
    return f"""<header class="site-head">
<div class="wrap head-row">
<a class="brand" href="/">{LOGO_IMG}</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open Menu"><span></span><span></span><span></span></button>
<nav class="nav" id="site-nav" aria-label="Main">{links}{join}</nav>
</div>
<script>
(function(){{var b=document.querySelector('.menu-btn'),n=document.getElementById('site-nav');
n.addEventListener('click',function(e){{if(e.target.closest('a[href^="#"]')&&n.classList.contains('open'))b.click();}});
b.addEventListener('click',function(){{var o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',String(!o));b.setAttribute('aria-label',o?'Open Menu':'Close Menu');n.classList.toggle('open',!o);document.body.classList.toggle('menu-open',!o);}});}})();
</script>
</header>
<main id="main">
"""


def cta_band(heading="Ready to <em>Go Low?</em>", text=None):
    text = text or (f"Structured practice and golf fitness plans in the Under Par app, a coach when you need one, "
                    f"and the Go Low Guarantee. ${PRICE} a month or ${ANNUAL_PRICE} a year.")
    return f"""<section class="cta-band">
<div class="wrap">
<h2>{heading}</h2>
<p>{text}</p>
<div class="hero-actions" style="justify-content:center"><a class="btn" href="{JOIN}">Get the App Plan for ${PRICE}/mo</a></div>
<p class="fine"><a href="{WAITLIST}">Join the Full Access waitlist</a></p>
</div>
</section>
"""


SOCIAL = [("Facebook", "https://www.facebook.com/Under-Par-Performance-Golf-102095152341941",
           '<path d="M14 8h3V4h-3c-2.8 0-5 2.2-5 5v2H7v4h2v9h4v-9h3l1-4h-4V9c0-.6.4-1 1-1z"/>'),
          ("X (Twitter)", "https://twitter.com/UnderParCoach",
           '<path d="M17.8 3h3.3l-7.2 8.2L22.4 21h-6.6l-5.2-6.8L4.6 21H1.3l7.7-8.8L1 3h6.8l4.7 6.2L17.8 3zm-1.2 16h1.8L7.3 4.9H5.4L16.6 19z"/>'),
          ("LinkedIn", "https://www.linkedin.com/company/78333110/",
           '<path d="M4.98 3.5a2.5 2.5 0 11-.01 5 2.5 2.5 0 01.01-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/>')]


IOS_APP = "https://apps.apple.com/us/app/under-par-performance-golf/id1671714766"
ANDROID_APP = "https://play.google.com/store/apps/details?id=io.everfit.wlunderparperformancegolf"
APPLE_SVG = '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M16.4 12.6c0-2.4 2-3.6 2.1-3.7-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9-.8 0-1.9-.9-3.2-.8-1.6 0-3.1 1-4 2.4-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8 1.5 0 1.9.8 3.2.8 1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8 0 0-2.5-1-2.5-3.9zM14 5.5c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1.1.1 2.1-.6 2.8-1.4z"/></svg>'
PLAY_SVG = '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M4 2.6c-.3.3-.5.8-.5 1.4v16c0 .6.2 1.1.5 1.4l9-9.4-9-9.4zm10.4 10.8 2.6 2.7-11 6.3 8.4-9zm3.9-4.2 3 1.7c.9.5.9 1.8 0 2.3l-3 1.7-2.9-2.9 2.9-2.8zM6 1.6l11 6.3-2.6 2.7L6 1.6z"/></svg>'


def app_links(note=True):
    note_html = ('<p class="app-note">The app is free to download, but you need an Under Par plan to log in. '
                 f'<a href="{JOIN}">Sign up first</a>, then sign in with the email you used.</p>') if note else ""
    return (f'<div class="app-links"><div class="app-btns">'
            f'<a class="app-btn" href="{IOS_APP}" rel="noopener">{APPLE_SVG}<span><small>Download on the</small>App Store</span></a>'
            f'<a class="app-btn" href="{ANDROID_APP}" rel="noopener">{PLAY_SVG}<span><small>Get it on</small>Google Play</span></a>'
            f'</div>{note_html}</div>')


def author_box(key):
    a = AUTHORS.get(key)
    if not a:
        return ""
    return (f'<aside class="author-box"><img src="{a["image"]}" alt="{esc(a["name"])}" width="72" height="72" loading="lazy">'
            f'<div><p class="kicker">Written by</p><h2><a href="{a["url"]}">{esc(a["name"])}</a></h2>'
            f'<p class="author-role">{esc(a["role"])}</p><p>{esc(a["bio"])}</p></div></aside>')


def footer():
    cats = "".join(f'<a href="/blogs/{k}">{v[0]}</a>' for k, v in CATEGORIES.items())
    return f"""</main>
<footer class="site-foot">
<div class="wrap foot-grid">
<div class="foot-brand"><a class="brand" href="/">{LOGO_IMG}</a>
<p class="foot-tag">Put in the work. <em>Go low.</em></p>
<p class="foot-blurb">Golf practice and fitness plans in the Under Par app, with a coach when you need one.</p>
<div class="foot-contact">
<a href="https://maps.google.com/?q=121+N.+Wayne+Avenue,+Suite+201,+Wayne,+PA+19087" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg><span>121 N. Wayne Avenue, Suite 201<br>Wayne, PA 19087</span></a>
<a href="mailto:team@underpargolfapp.com"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg><span>team@underpargolfapp.com</span></a>
</div>
<div class="social">{"".join(f'<a href="{u}" aria-label="{n}" rel="noopener"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">{p}</svg></a>' for n, u, p in SOCIAL)}</div></div>
<div><h3>Coaching</h3><a href="/pages/practice-plan">Practice Plan</a><a href="/pages/workout">Golf Workouts</a><a href="/pages/swing-coaching">Swing Coaching</a><a href="/pages/playing-strategies">Playing Strategy</a><a href="/pages/mindset-coaching">Mindset Coaching</a><a href="/pages/app-guide">The App</a></div>
<div><h3>Learn</h3>{cats}<a href="/pages/download">Free Practice Sessions</a></div>
<div><h3>Company</h3><a href="/pages/our-mission">Our Mission</a><a href="/pages/coaches">Coaches</a><a href="/pages/player-testimonials">Players</a><a href="/pages/contact-us">Contact</a></div>
</div>
<div class="wrap foot-legal"><span>© {datetime.date.today().year} Scratch Golf, Inc. d/b/a Under Par</span><a href="/policies/privacy-policy">Privacy Policy</a><a href="/policies/terms-of-service">Terms of Service</a></div>
</footer>
</body>
</html>
"""


ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Under Par Golf", "url": SITE + "/",
       "alternateName": ["Under Par Performance Golf", "UnderPar", "Under Par Golf App"],
       "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/Under_Par_Golf_-_Full_Logo.webp"},
       "email": "team@underpargolfapp.com",
       "address": {"@type": "PostalAddress", "streetAddress": "121 N. Wayne Avenue, Suite 201",
                   "addressLocality": "Wayne", "addressRegion": "PA", "postalCode": "19087",
                   "addressCountry": "US"},
       "sameAs": ["https://twitter.com/UnderParCoach",
                  "https://www.facebook.com/Under-Par-Performance-Golf-102095152341941",
                  "https://www.linkedin.com/company/78333110/",
                  "https://apps.apple.com/us/app/under-par-performance-golf/id1671714766",
                  "https://play.google.com/store/apps/details?id=io.everfit.wlunderparperformancegolf"]}
AUTHORS = {
    "scott": {"name": "Scott Deakins", "role": "Founder and Coach, Under Par Golf", "url": "/pages/coaches",
              "image": "/assets/img/Screen_Shot_2022-05-07_at_11.07.53_AM.webp",
              "bio": "Coach Scott started Under Par to combine his passions for software and golf. He takes a holistic "
                     "approach, starting with a player's goals and working backward, and helps golfers with every part of "
                     "their game, from swing mechanics to pre-shot routine to practice regimen."},
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "name": "Under Par Golf", "url": SITE + "/",
           "alternateName": ["Under Par Performance Golf", "UnderPar"], "publisher": {"@id": SITE + "/#org"}}
SERVICE = {"@type": "Service", "name": "Under Par golf practice and fitness plans", "serviceType": "Online golf practice and fitness plans",
           "provider": {"@id": SITE + "/#org"}, "areaServed": "Worldwide",
           "offers": [
               {"@type": "Offer", "name": "App Plan, monthly", "price": str(PRICE), "priceCurrency": "USD",
                "url": SITE + JOIN, "availability": "https://schema.org/InStock",
                "description": "Practice and golf fitness plans in the Under Par app, coach access as needed and the Go Low Guarantee, billed monthly"},
               {"@type": "Offer", "name": "App Plan, annual", "price": str(ANNUAL_PRICE), "priceCurrency": "USD",
                "url": SITE + JOIN, "availability": "https://schema.org/InStock",
                "description": "The App Plan, one payment of $490 for 12 months, charged at sign-up"}]}


def crumbs(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}


def write(path, doc):
    target = OUT / ("index.html" if path == "/" else path.strip("/") + ".html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)


FULL_NOTE = (f'<div class="callout full-note"><p><strong>The App Plan (${PRICE}/month) includes access to a coach when you need one, plus the Go Low Guarantee.</strong> '
             f'Want your own dedicated coach with unlimited swing reviews? That\'s Full Access, which is currently full. '
             f'<a href="{WAITLIST}">Join the Full Access waitlist</a>.</p></div>')


SKILLS = [("driver", "Driver"), ("fairway_woods_hybrids", "Fairway Woods / Hybrids"), ("irons", "Irons"), ("wedges", "Wedges"),
          ("chipping", "Chipping"), ("bunker_game", "Bunker Game"), ("short_putting", "Short Putting"), ("lag_putting", "Lag Putting")]


def opts(values, placeholder="Choose…"):
    return f'<option value="" disabled selected>{placeholder}</option>' + "".join(f'<option>{v}</option>' for v in values)


def signup_form(plan, mode="checkout"):
    """mode: "checkout" = survey, then Stripe (plan fixed); "choose" = survey with a plan picker, then Stripe
    (landing pages); "welcome" = survey after payment (no Stripe step, carries session_id)."""
    checkout = STRIPE_ANNUAL if plan == "annual" else STRIPE_MONTHLY
    price = f"${ANNUAL_PRICE} for 12 months, charged in full today," if plan == "annual" else f"${PRICE} a month"
    if mode == "welcome":
        last_hint = '<input type="hidden" name="session_id" value=""><p class="hint">This sets up your practice and fitness plans in the app. Use the email you want to log in to the app with.</p>'
        submit = "Finish Setup"
    elif mode == "choose":
        last_hint = (f'<fieldset class="plan-choice"><legend>Your plan</legend>'
                     f'<label><input type="radio" name="plan_choice" value="monthly" checked><span><strong>${PRICE}/month</strong> · cancel anytime</span></label>'
                     f'<label><input type="radio" name="plan_choice" value="annual"><span><strong>${ANNUAL_PRICE}/year</strong> · one payment today for 12 months (save ${ANNUAL_SAVE}). Not a free trial.</span></label></fieldset>'
                     '<p class="hint">Next you\'ll pay on Stripe\'s secure checkout. Your answers set up your practice and fitness plans in the app.</p>')
        submit = "Continue to Secure Payment"
    else:
        last_hint = f'<p class="hint">Next you\'ll pay {price} on Stripe\'s secure checkout. Your answers set up your practice and fitness plans in the app.</p>'
        submit = "Continue to Secure Payment"
    ratings = "".join(
        f'<div class="rate"><span class="rate-label">{label}</span><div class="rate-opts" role="radiogroup" aria-label="{label}">'
        + "".join(f'<label><input type="radio" name="{key}" value="{n}"{" required" if n == 1 else ""} data-msg="Rate your {label.lower()} from 1 to 5."><span>{n}</span></label>' for n in range(1, 6))
        + "</div></div>" for key, label in SKILLS)
    done = ' data-done="survey-done"' if mode == "welcome" else ""
    return f"""<form class="up-form up-signup" data-plan="{plan}" data-mode="{mode}"{done} data-hook="{SIGNUP_HOOK}" data-checkout="{checkout}" data-checkout-monthly="{STRIPE_MONTHLY}" data-checkout-annual="{STRIPE_ANNUAL}" novalidate>
<ol class="progress"><li class="on">Your Game</li><li>Your Goals</li><li>About You</li></ol>
<fieldset class="step"><legend>Rate each part of your game</legend><p class="hint">1 = needs a lot of work · 5 = a real strength</p>
<div class="rate-grid">{ratings}</div></fieldset>
<fieldset class="step" hidden><legend>Your goals and schedule</legend>
<div class="row2"><label>Typical golf score<input type="number" name="typical_score" min="50" max="160" inputmode="numeric" required data-msg="Enter your typical 18-hole score." placeholder="e.g. 92"></label>
<label>Scoring goal<select name="scoring_goal" required data-msg="Pick a scoring goal.">{opts(["Break 100", "Break 90", "Break 80", "Break Par", "Lower my handicap"])}</select></label></div>
<div class="row3"><label>Practice days per week<select name="practice_days" required data-msg="How many days a week can you practice?">{opts([str(n) for n in range(1, 8)])}</select></label>
<label>Fitness days per week<select name="fitness_days" required data-msg="How many days a week can you train?">{opts([str(n) for n in range(0, 7)])}</select></label>
<label>Playing days per week<select name="playing_days" required data-msg="How often do you play?">{opts([str(n) for n in range(0, 8)])}</select></label></div>
<label>What parts of your game do you most want to improve?<textarea name="coaching_needs" rows="3" placeholder="e.g. driver accuracy, lag putting, course management"></textarea></label>
<label>Other goals <span class="opt">(optional)</span><textarea name="other_goals" rows="3" placeholder="Tournaments, club championship, playing with your kids…"></textarea></label>
</fieldset>
<fieldset class="step" hidden><legend>About you</legend>
<div class="row2"><label>First name<input name="first_name" autocomplete="given-name" required data-msg="Enter your first name."></label>
<label>Last name<input name="last_name" autocomplete="family-name" required data-msg="Enter your last name."></label></div>
<div class="row2"><label>Email<input type="email" name="email" autocomplete="email" required data-msg="Enter a valid email address."></label>
<label>Phone <span class="opt">(optional)</span><input type="tel" name="phone" autocomplete="tel"></label></div>
<label class="trap" aria-hidden="true">Leave this empty<input name="hp_field_x" tabindex="-1" autocomplete="off"></label>
{last_hint}
</fieldset>
<p class="form-error" role="alert" hidden></p>
<div class="form-nav"><button type="button" class="btn btn-ghost back" hidden>Back</button><button type="button" class="btn next">Next</button><button type="submit" class="btn submit" hidden>{submit}</button></div>
</form>
<script src="{asset("forms.js")}" defer></script>"""


def waitlist_form():
    return f"""<form class="up-form up-waitlist" data-hook="{WAITLIST_HOOK}" data-done="waitlist-done" novalidate>
<div class="row2"><label>First name<input name="first_name" autocomplete="given-name" required data-msg="Enter your first name."></label>
<label>Last name<input name="last_name" autocomplete="family-name" required data-msg="Enter your last name."></label></div>
<div class="row2"><label>Email<input type="email" name="email" autocomplete="email" required data-msg="Enter a valid email address."></label>
<label>Phone <span class="opt">(optional)</span><input type="tel" name="phone" autocomplete="tel"></label></div>
<label>Typical golf score <span class="opt">(optional)</span><input type="number" name="typical_score" min="50" max="160" inputmode="numeric" placeholder="e.g. 85"></label>
<label>What do you want to work on with a coach? <span class="opt">(optional)</span><textarea name="goals" rows="3"></textarea></label>
<label class="trap" aria-hidden="true">Leave this empty<input name="hp_field_x" tabindex="-1" autocomplete="off"></label>
<p class="form-error" role="alert" hidden></p>
<div class="form-nav"><button type="submit" class="btn submit">Join the Full Access Waitlist</button></div>
</form>
<div id="waitlist-done" class="form-done" hidden><p class="kicker">You're on the list</p><h2>Thanks, <span class="who"></span>.</h2>
<p>We'll email you as soon as a Full Access spot opens. In the meantime, the <a href="/pages/join-today">App Plan</a> gets you practice and fitness plans today from ${PRICE}/month.</p></div>
<script src="{asset("forms.js")}" defer></script>"""


def buy_button(plan, ghost=False, label=None, cls=""):
    """A buy button that goes straight to Stripe. forms.js adds client_reference_id and fires begin_checkout."""
    url = STRIPE_ANNUAL if plan == "annual" else STRIPE_MONTHLY
    label = label or (f"Or pay ${ANNUAL_PRICE}/year upfront (save ${ANNUAL_SAVE})" if plan == "annual" else f"Join for ${PRICE}/mo")
    classes = " ".join(c for c in ["btn", "buy-btn", "btn-ghost" if ghost else "", cls] if c)
    return f'<a class="{classes}" href="{url}" data-buy="{plan}" rel="nofollow">{label}</a>'


LP_QUOTES = [("20 → 13", "The practice is fun, it changes every few weeks and I'm seeing the results on the course.", "Ian N."),
             ("4 career lows", "I have shot 4 new career lows in the first 3 months of working with the Under Par programming.", "Paul F."),
             ("Held accountable", "The structure combined with the accountability has helped me improve all areas of the game.", "Michael R."),
             ("First time breaking 80", "It's putting pressure on you during practice sessions, which then you can take to the course.", "John M.")]


def lp_quotes():
    return ('<ul class="lp-quotes" aria-label="Player results">' + "".join(
        f'<li><span class="lp-stars" aria-hidden="true">★★★★★</span><strong>{esc(r)}</strong> “{esc(q)}” <span class="lp-who">{esc(w)}</span></li>'
        for r, q, w in LP_QUOTES) + '</ul>')


def sticky_buy():
    return f'<div class="lp-sticky"><a class="btn" href="#survey" data-pick="monthly">Start My Plan</a></div>'


def render(text):
    return (text.replace("{{JOIN}}", JOIN).replace("{{PRICE}}", str(PRICE))
            .replace("{{SIGNUP_URL}}", SIGNUP_URL).replace("{{MONTHLY_URL}}", MONTHLY_URL)
            .replace("{{ANNUAL_URL}}", ANNUAL_URL).replace("{{ANNUAL_PRICE}}", str(ANNUAL_PRICE)).replace("{{ANNUAL_SAVE}}", str(ANNUAL_SAVE))
            .replace("{{FULL_PRICE}}", str(FULL_PRICE)).replace("{{WAITLIST}}", WAITLIST)
            .replace("{{FULL_ACCESS}}", FULL_NOTE).replace("{{CDN}}", SHOP).replace("{{ART}}", ART).replace("{{SIGNUP_HOOK}}", SIGNUP_HOOK).replace("{{WAITLIST_HOOK}}", WAITLIST_HOOK).replace("{{PDF_HOOK}}", PDF_HOOK).replace("{{STRIPE_MONTHLY}}", STRIPE_MONTHLY).replace("{{STRIPE_ANNUAL}}", STRIPE_ANNUAL)
            .replace("{{SIGNUP_FORM_MONTHLY}}", signup_form("monthly")).replace("{{SIGNUP_FORM_ANNUAL}}", signup_form("annual"))
            .replace("{{SIGNUP_FORM_CHOOSE}}", signup_form("monthly", "choose")).replace("{{SIGNUP_FORM_WELCOME}}", signup_form("monthly", "welcome"))
            .replace("{{BUY_MONTHLY}}", buy_button("monthly")).replace("{{BUY_ANNUAL}}", buy_button("annual", ghost=True))
            .replace("{{LP_QUOTES}}", lp_quotes()).replace("{{STICKY_BUY}}", sticky_buy())
            .replace("{{WAITLIST_FORM}}", waitlist_form()).replace("{{APP_LINKS}}", app_links()).replace("{{APP_LINKS_PLAIN}}", app_links(False)))


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    pages, posts = load("pages"), load("posts")
    posts.sort(key=lambda p: str(p["date"]), reverse=True)
    for key in [k for k in CATEGORIES if not any(x["category"] == k for x in posts)]:
        del CATEGORIES[key]
    sitemap = []

    def card(p):
        cat = CATEGORIES[p["category"]][0]
        thumb = f'<img class="thumb" src="{esc(p["image"])}" alt="" loading="lazy">' if p.get("image") else ""
        return (f'<a class="post-card" href="{p["path"]}">{thumb}<span class="kicker">{cat}</span>'
                f'<h3>{esc(p["title"])}</h3><p>{esc(p["description"])}</p>'
                f'<span class="meta">{max(2, round(p["words"] / 230))} min read</span></a>')

    # Pages
    for p in pages:
        trail = [("Home", "/")] + ([(p["crumb"], p["path"])] if p["path"] != "/" else [])
        schema = {"@context": "https://schema.org", "@graph": ([WEBSITE] if p["path"] == "/" else []) + [ORG, SERVICE, crumbs(trail)] + p.get("schema", [])}
        body = render(p["html"].replace("{{HERO_IMG}}", hero_img(p["hero"]) if p.get("hero") else ""))
        if p.get("faq"):
            body += '<h2>Common questions</h2>' + "".join(
                f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in p["faq"].items())
            schema["@graph"].append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"].items()]})
        if p.get("featured"):
            picks = [x for f in p["featured"] for x in posts if x["path"] == f]
            body = body.replace("<!--LATEST-->", '<div class="post-grid">' + "".join(card(x) for x in picks) + "</div>")
        if p["path"] == "/pages/blog":
            groups = []
            for key, (name, blurb) in CATEGORIES.items():
                items = [x for x in posts if x["category"] == key]
                if items:
                    groups.append(f'<section class="cat-block"><div class="cat-head"><h2><a href="/blogs/{key}">{name}</a></h2>'
                                  f'<p>{blurb}</p></div><div class="post-grid">{"".join(card(x) for x in items)}</div></section>')
            body = body.replace("<!--BLOG-->", "".join(groups))
        doc = head(p["title"], p["description"], p["path"], schema, hero=p.get("hero")) + header(p["path"], p.get("landing", False))
        if p.get("noindex"):
            doc = doc.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n<meta name=\"robots\" content=\"noindex\">", 1)
        doc += body if p.get("raw") else f'<article class="wrap page prose">{body}</article>'
        if not p.get("no_cta"):
            doc += cta_band()
        write(p["path"], doc + footer())
        if not p.get("noindex"):
            sitemap.append(p["path"])

    # Category hubs
    for key, (name, blurb) in CATEGORIES.items():
        items = [x for x in posts if x["category"] == key]
        path = f"/blogs/{key}"
        schema = {"@context": "https://schema.org", "@graph": [ORG, crumbs([("Home", "/"), ("Blog", "/pages/blog"), (name, path)])]}
        doc = head(f"{name} tips and drills | Under Par Performance Golf", blurb, path, schema) + header("/pages/blog")
        doc += (f'<section class="wrap page"><p class="crumbs"><a href="/pages/blog">Blog</a> / {name}</p>'
                f'<h1>{name}</h1><p class="lede">{blurb}</p><div class="post-grid">{"".join(card(x) for x in items)}</div></section>')
        write(path, doc + cta_band() + footer())
        sitemap.append(path)

    # Posts
    for p in posts:
        name = CATEGORIES[p["category"]][0]
        trail = [("Home", "/"), ("Blog", "/pages/blog"), (name, f"/blogs/{p['category']}"), (p["title"], p["path"])]
        art = {"@type": "BlogPosting", "headline": p["title"], **({"image": {"@type": "ImageObject", "url": SITE + p["image"], "caption": p.get("image_alt", p["title"])}} if p.get("image") else {}), "description": p["description"],
               "datePublished": str(p["date"]), "dateModified": str(p["updated"]),
               "author": ({"@type": "Person", "name": AUTHORS[p["author"]]["name"], "jobTitle": AUTHORS[p["author"]]["role"],
                           "url": SITE + AUTHORS[p["author"]]["url"], "worksFor": {"@id": SITE + "/#org"}}
                          if p.get("author") in AUTHORS else
                          {"@type": "Organization", "name": "Under Par Coaching Team", "url": SITE + "/pages/coaches"}),
               "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": SITE + p["path"]}
        graph = [ORG, art, crumbs(trail)]
        if p.get("faq"):
            graph.append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"].items()]})
        related = [x for x in posts if x is not p and x["category"] == p["category"]][:2]
        related += [x for x in posts if x is not p and x not in related and x["category"] in p.get("related", [])][: 3 - len(related)]
        faq_html = ""
        if p.get("faq"):
            faq_html = '<h2>Common questions</h2>' + "".join(
                f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in p["faq"].items())
        updated = datetime.date.fromisoformat(str(p["updated"])).strftime("%B %-d, %Y")
        doc = head(p.get("seo_title", p["title"] + " | Under Par Golf"), p["description"], p["path"],
                   {"@context": "https://schema.org", "@graph": graph}, "article", p.get("image")) + header("/pages/blog")
        doc += f"""<article class="wrap post">
<p class="crumbs"><a href="/pages/blog">Blog</a> / <a href="/blogs/{p['category']}">{name}</a></p>
<h1>{esc(p['title'])}</h1>
{f'<img class="post-hero{' is-chart' if p.get('image_fit') == 'contain' else ''}" src="{esc(p["image"])}" alt="{esc(p.get("image_alt", p["title"]))}">' if p.get("image") else ""}
<p class="post-meta">{f'By <a href="{AUTHORS[p["author"]]["url"]}">{AUTHORS[p["author"]]["name"]}</a>' if p.get("author") in AUTHORS else "Under Par Coaching Team"} · Updated <time datetime="{p['updated']}">{updated}</time> · {max(2, round(p['words'] / 230))} min read</p>
<div class="prose">{render(p['html'])}{faq_html}</div>
{author_box(p.get("author"))}
<aside class="coach-note"><h2>Want sessions like this every week?</h2>
<p>The Under Par App Plan gives you structured practice and golf fitness plans with video drills, results tracking and a coach when you need one, backed by the Go Low Guarantee. ${PRICE} a month.</p>
<a class="btn" href="{JOIN}">Get the App Plan</a></aside>
</article>
<section class="wrap related"><h2>Keep reading</h2><div class="post-grid">{"".join(card(x) for x in related)}</div></section>
"""
        write(p["path"], doc + footer())
        if not p.get("noindex"):
            sitemap.append(p["path"])

    # 404
    (OUT / "404.html").write_text(head("Page not found | Under Par Performance Golf", "Page not found.", "/404", {"@context": "https://schema.org", "@graph": [ORG]})
                                  + header("") + '<section class="wrap page"><h1>That page went out of bounds.</h1>'
                                  '<p class="lede">Try the <a href="/pages/blog">blog</a>, the <a href="/pages/sample-practice-plan">free practice plan</a>, or head <a href="/">home</a>.</p></section>' + footer())

    # Redirects
    migrated = {p["path"] for p in posts}
    lines = ["# Old Shopify URLs", "/pages/reviews  /pages/player-testimonials  301",
             "/pages/training  /pages/resources  301", "/blogs  /pages/blog  301", "/blog  /pages/blog  301",
             f"/account  {JOIN}  301", f"/account/login  /pages/app-guide  301", f"/account/*  {JOIN}  301", f"/cart  {JOIN}  301", f"/collections/*  {JOIN}  302", f"/products/*  {JOIN}  302",
             "", "# Old Shopify sitemap files", "/sitemap_pages_1.xml  /sitemap.xml  301", "/sitemap_blogs_1.xml  /sitemap.xml  301",
             "/sitemap_products_1.xml  /sitemap.xml  301", "/sitemap_collections_1.xml  /sitemap.xml  301",
             "", "# Staging hosts: send everything to the main domain",
             "https://underpargolf.netlify.app/*  https://underpargolfapp.com/:splat  301!",
             "https://offer.underpargolfapp.com/*  https://underpargolfapp.com/:splat  301!",
             "", "# Old Shopify pages that had search demand (traffic plan, Nov 30)",
             "/pages/golf-practice-plan-landing  /pages/practice-plan  301",
             "/pages/golf-academy  /pages/join-today  301",
             "/pages/join  /pages/join-today  301",
             "/pages/join-the-under-par-team  /pages/join-today  301",
             "/pages/join-the-under-par-team-annually  /pages/join-today  301",
             "/pages/welcome-to-the-team  /pages/app-guide  301",
             "/pages/successful-sign-up  /pages/app-guide  301",
             "/pages/secret-to-better-golf  /pages/download  301",
             "/pages/pro-putting-hack  /pages/download  301",
             "/blogs/:blog/tagged/*  /blogs/:blog  301",
             "", "# Retired form previews", f"/pages/join-preview-monthly  {MONTHLY_URL}  301", f"/pages/join-preview-annual  {ANNUAL_URL}  301",
             "", "# Posts not migrated yet: send to their topic page (302 until migrated)"]
    for old in OLD_POSTS:
        path = "/blogs/" + old
        cat = old.split("/")[0]
        if path not in migrated:
            lines.append(f"{path}  {'/blogs/' + cat if cat in CATEGORIES else '/pages/blog'}  302")
    for cat in ["daily-mindset-2", "golf-content", "scratch-golfs-guide-to-putting", "short-game-improvement-guide", "mindset", "the-blog", "full-swing-guide-from-scratch-golf", "playing-strategies-for-golfers"]:
        if cat in CATEGORIES:
            continue
        lines.append(f"/blogs/{cat}  /pages/blog  302")
    lines += ["", "# Old Shopify article/file image URLs -> self-hosted copies"]
    for img in sorted({p.get("image") for p in posts if p.get("image")}):
        stem = img.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        for folder in ("articles", "files"):
            for ext in ("jpg", "jpeg", "png", "webp"):
                lines.append(f"/cdn/shop/{folder}/{stem}.{ext}  {img}  301")
    (OUT / "_redirects").write_text("\n".join(lines) + "\n")

    today = datetime.date.today().isoformat()
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{SITE}{'' if u == '/' else u}</loc><lastmod>{today}</lastmod></url>\n" for u in sitemap) + "</urlset>\n")
    shutil.copy(OUT / "assets" / "favicon.ico", OUT / "favicon.ico")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /404\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(pages)} pages, {len(CATEGORIES)} topic hubs, {len(posts)} posts -> {OUT}")


if __name__ == "__main__":
    build()
