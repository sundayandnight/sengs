#!/usr/bin/env python3
"""Seng's Martial Arts: the current sengsmma.ca design, rebuilt static with SEO/AEO fixes and PushPress hooks.
Writes to /home/claude/sengs-classic. Run: python3 build.py"""
import json, html, os, shutil, sys
sys.path.insert(0, "/home/claude/sengs-build")
SRC = os.path.dirname(os.path.abspath(__file__))
THEME = os.environ.get("THEME", "classic")
OUT = "/home/claude/sengs-classic" if THEME == "classic" else "/home/claude/sengs-fight"
SITE = "https://sengsmma.ca"
E = html.escape

# Content shared with the night poster build (all copy taken from sengsmma.ca).
import importlib.util
spec = importlib.util.spec_from_file_location("np", "/home/claude/sengs-build/build.py")
src = open("/home/claude/sengs-build/build.py").read().split("# ---------- index ----------")[0]
src = src.replace('OUT = "/home/claude/sengs-site"', 'OUT = "/tmp/unused"')
ns = {}
exec(src, ns)
FAQ, COACHES, REVIEWS, SCHED = ns["FAQ"], ns["COACHES"], ns["REVIEWS"], ns["SCHED"]
SCHOOL, TEAM, crumbs = ns["SCHOOL"], ns["TEAM"], ns["crumbs"]
SCHOOL = dict(SCHOOL); SCHOOL["image"] = SITE + "/images/real/team-2026.jpg"; SCHOOL["logo"] = SITE + "/images/sengs-logo.jpg"
SCHOOL["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": "5.0", "reviewCount": "24", "bestRating": "5"}
SCHOOL["hasMap"] = "https://maps.google.com/?cid=2914232886142917717"
TEAM = dict(TEAM); TEAM["url"] = SITE + "/ape-jiu-jitsu"; TEAM["logo"] = SITE + "/images/real/ape-crest.jpg"

# The current site's FAQ also has "What to expect in your first class".
FAQ = [("What to expect in your first class", "Shoes come off at the bench by the door. Tell whoever is there it is your first night. Jiu jitsu classes warm up and stretch, drill submissions, sweeps and escapes, then finish with live sparring. Somebody shows you before anybody expects anything, and the first two classes are free.")] + list(FAQ)
FAQLD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

IMG = {  # local file -> path used on the live site
 "class-live": "class-live.jpg", "the-room": "the-room.jpg", "team-2026": "team-2026.jpg", "kids-medals": "kids-medals.jpg",
 "women-01": "women-01.jpg", "women-02": "women-02.jpg", "team-medals": "team-medals.jpg", "entrance-wide": "entrance-wide.jpg",
 "coach-chad": "coach-chad.jpg", "coach-kelsie": "coach-kelsie.jpg", "coach-darian": "coach-darian.jpg", "ape-crest": "ape-crest.jpg",
 "card-bjj": "card-bjj.jpg", "card-karate": "card-karate.jpg", "card-mma": "card-mma.jpg", "logo": "logo.jpg"}
def img(k): return "images/" + IMG[k]

OG = {"/": "the-room", "/programs": "class-live", "/kids": "kids-medals", "/ape-jiu-jitsu": "team-medals"}

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap" rel="stylesheet">'
         if THEME == "classic" else '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">')
THEMECSS = "" if THEME == "classic" else '\n<link rel="stylesheet" href="css/fight.css">'
def head(title, desc, path, ld):
    lds = "".join(f'\n<script type="application/ld+json">\n{json.dumps(x, indent=1, ensure_ascii=False)}\n</script>' for x in ld)
    return f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Seng's Martial Arts School">
<meta property="og:locale" content="en_CA">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/{img(OG[path])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="CA-ON"><meta name="geo.placename" content="Kingsville">
<meta name="theme-color" content="#0b0807">
<link rel="icon" href="images/logo.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONTS}
<link rel="stylesheet" href="css/site.css">{THEMECSS}{lds}
</head>
<body>
'''

PHONE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'

def header(active):
    items = [("index.html#programs", "Programs"), ("index.html#family", "Who teaches"), ("index.html#hours", "Hours"),
             ("programs.html#schedule", "Schedule"), ("kids.html", "Kids"), ("ape-jiu-jitsu.html", "Ape Jiu Jitsu"), ("index.html#reviews", "Testimonials")]
    li = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{t}</a></li>' for h, t in items)
    return f'''<a class="skip" href="#main" style="position:absolute;left:-9999px">Skip to content</a>
<div class="notice" role="status">First two classes are free. <a href="index.html#trial" data-book>Book yours</a></div>
<header class="nav"><nav class="wrap" aria-label="Main">
  <a class="logo" href="index.html" aria-label="Seng's Martial Arts, home"><img src="images/logo.jpg" alt="Seng's Martial Arts School crest" width="60" height="60"></a>
  <ul>{li}</ul>
  <div class="right"><a class="tel" href="tel:+15193245307">{PHONE}<span>(519) 324-5307</span></a><a class="pill" href="index.html#trial" data-book>Inquire about classes</a></div>
</nav></header>
<main id="main">
'''

def footer():
    return '''</main>
<footer class="foot"><div class="wrap">
  <div class="cols">
    <div><div class="brand"><img src="images/logo.jpg" alt="Seng's Martial Arts School crest" width="52" height="52"><div><b>Seng's Martial Arts School</b>Kingsville, Ontario</div></div><p>A family school on Pearl Street. Open Monday to Friday from five.</p></div>
    <div><h4>Programs</h4><ul><li><a href="programs.html#jiu-jitsu">Brazilian Jiu Jitsu</a></li><li><a href="programs.html#karate">Karate</a></li><li><a href="programs.html#mma">Mixed Martial Arts</a></li><li><a href="kids.html">Kids classes</a></li><li><a href="ape-jiu-jitsu.html">Ape Jiu Jitsu team</a></li></ul></div>
    <div><h4>Find us</h4><address style="font-style:normal">47 Pearl St East<br>Kingsville, ON N9Y 1K3</address><p style="margin:8px 0 0"><a href="tel:+15193245307">(519) 324-5307</a><br><a href="mailto:SengMAF@gmail.com">SengMAF@gmail.com</a></p><p style="margin:12px 0 0"><a href="https://maps.google.com/?cid=2914232886142917717">5.0 on Google · 24 reviews</a></p></div>
    <div><h4>Follow</h4><ul><li><a href="https://www.instagram.com/sengsmartialartsandfitness/">Seng's on Instagram</a></li><li><a href="https://www.facebook.com/profile.php?id=100057097734502">Seng's on Facebook</a></li><li><a href="https://www.instagram.com/ape.bjj/">Ape Jiu Jitsu on Instagram</a></li><li><a href="https://www.facebook.com/profile.php?id=100070638803691">Ape Jiu Jitsu on Facebook</a></li></ul></div>
  </div>
  <p class="towns">Training students from Kingsville, Leamington, Essex, Harrow, Ruthven, Cottam and Wheatley.</p>
  <div class="bar"><span>© 2026 Seng's Martial Arts School</span><span><a href="/privacy">Privacy</a> · <a href="/terms">Terms</a></span><span>47 Pearl St East · Monday to Friday, 5 to 9pm</span></div>
</div></footer>
<script src="js/config.js"></script>
<script src="js/site.js"></script>
</body>
</html>
'''

def faq_html(items):
    return "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items)

def coaches_html():
    out = ""
    for f, n, r, creds in COACHES:
        role, arts = r.split(" · ")
        key = f.replace(".jpg", "")
        out += f'''<article class="coach"><img src="{img(key)}" alt="{E(n)}, {role.lower()} at Seng's Martial Arts." loading="lazy" width="400" height="500">
<h3>{E(n)}</h3><div class="role">{E(role)} · {E(arts)}</div><ul>{"".join(f"<li>{E(c)}</li>" for c in creds.split(chr(10)))}</ul></article>'''
    return out

def reviews_html():
    return "".join(f'<figure><span class="stars" aria-label="5 out of 5 stars">★★★★★</span><blockquote>{E(t)}</blockquote><figcaption><i>{"".join(w[0] for w in n.replace(".","").split())}</i>{E(n)} · Google review</figcaption></figure>' for t, n in REVIEWS + [("My grandson has been in this program since he was 4 years old. He is now 7 years old.", "Augustine V."), ("Great atmosphere at this gym, thanks for the hospitality. Will definitely make it back to train.", "Steven R.")])

TRIAL = '''<section class="sec trial" id="trial" aria-labelledby="trial-h">
  <img src="images/the-room.jpg" alt="" loading="lazy">
  <div class="wrap split" style="align-items:start">
    <div>
      <p class="eyebrow">First two classes, free</p>
      <h2 class="h2" id="trial-h" data-form-title>Come in for two classes. Decide after.</h2>
      <p class="mute" style="margin-top:22px;max-width:44ch">No sign-up fee, no contract to read, nothing to cancel. Train and see whether the room suits you. Most people know by the second night.</p>
      <p class="mute" style="max-width:44ch">Shoes come off at the bench by the door. That is the whole ritual.</p>
      <dl class="contact"><div><dt>Where</dt><dd>47 Pearl St East<br>Kingsville, ON N9Y 1K3</dd></div><div><dt>Call</dt><dd><a href="tel:+15193245307">(519) 324-5307</a></dd></div><div><dt>Email</dt><dd><a href="mailto:SengMAF@gmail.com">SengMAF@gmail.com</a></dd></div></dl>
    </div>
    <div>
      <div data-grow-trial></div>
      <form class="form" data-trial-form novalidate>
        <input type="hidden" name="kind" value="trial">
        <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
        <div><label for="f-name">Name</label><input id="f-name" name="name" required autocomplete="name"></div>
        <div class="row2"><div><label for="f-email">Email</label><input id="f-email" name="email" type="email" required autocomplete="email"></div><div><label for="f-phone">Phone (optional)</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div></div>
        <div class="row2"><div><label for="f-prog">What you want to try</label><select id="f-prog" name="program" required><option value="" disabled selected>Pick one</option><option>Brazilian Jiu Jitsu</option><option>Karate</option><option>Mixed Martial Arts</option><option>Not sure yet</option></select></div>
        <div><label for="f-for">Training for</label><select id="f-for" name="training_for" required><option value="" disabled selected>Pick one</option><option>Myself</option><option>My child</option><option>Both of us</option></select></div></div>
        <div><label for="f-group">Kids age group (if a child is training)</label><select id="f-group" name="group"><option value="">Not for a child</option><option>Ages 5 to 7</option><option>Ages 8 to 10</option><option>Ages 11 to 14</option></select></div>
        <div><label for="f-notes">Anything we should know (optional)</label><textarea id="f-notes" name="notes"></textarea></div>
        <div><button class="pill solid" type="submit">Inquire about classes</button></div>
        <p class="small">We use this to reply to you, nothing else. See our <a href="/privacy">privacy policy</a>.</p>
      </form>
      <div class="ok" data-form-done hidden><h3 class="h3">Thanks. The team will get back to you.</h3><p class="mute">If it is a weeknight after five, calling <a href="tel:+15193245307">(519) 324-5307</a> is faster.</p></div>
    </div>
  </div>
</section>'''

# ---------- schedule helpers ----------
def tmin(s):  # "5:45" (pm)
    h, m = s.split(":"); return (int(h) + 12) * 60 + int(m)
def rng(s):
    a, b = s.replace("pm", "").split(" to "); return tmin(a), tmin(b)
KIND = {"bjj": ("Brazilian Jiu Jitsu", "b-bjj"), "karate": ("Karate", "b-kar"), "mma": ("Mixed Martial Arts", "b-mma")}
def kind(tags): return KIND["mma" if "mma" in tags else "karate" if "karate" in tags else "bjj"]
def label(name, who):
    if name.startswith("Kids"): return who
    return {"Adult jiu jitsu, gi": "Adults, gi", "Adult jiu jitsu, no-gi": "Adults, no-gi", "Gi fundamentals": "Gi fundamentals, 14 and up",
            "Kickboxing and MMA": "Kickboxing / MMA, adults", "No-gi open mat": "Adults, no-gi open mat"}[name]

def week_grid():
    HR = 200
    cols = ""
    for day, classes in SCHED:
        blocks = ""
        for t, name, who, tags in classes:
            a, b = rng(t); k, cls = kind(tags)
            blocks += f'<div class="blk {cls}" style="top:{(a-17*60)*HR/60+4:.0f}px;height:{(b-a)*HR/60-8:.0f}px"><small>{k}</small><strong>{E(label(name, who))}</strong><em>{E(t)}</em></div>'
        cols += f'<div class="col" role="listitem" aria-label="{day}">{blocks}</div>'
    hrs = "".join(f'<span style="top:{i*HR}px">{h}</span>' for i, h in enumerate(["5", "6", "7", "8"]))
    heads = '<div></div>' + "".join(f'<div class="dh">{d[:3]}</div>' for d, _ in SCHED)
    return f'<div class="weekwrap" aria-hidden="true"><div class="week" style="margin-top:0">{heads}</div><div class="week" style="margin-top:0"><div class="hrs">{hrs}</div>{cols}</div></div>'

def day_list():
    out = ""
    for day, classes in SCHED:
        out += f'<h3>{day}</h3><ul>' + "".join(f'<li><span>{E(kind(tags)[0])}: {E(label(n, w))}</span><span class="mute">{E(t)}</span></li>' for t, n, w, tags in classes) + "</ul>"
    return f'<div class="daylist">{out}<h3>Saturday</h3><ul><li><span>Team competition class</span><span class="mute">Invite only</span></li></ul></div>'

def course(cid, name, desc, prov=True):
    return {"@context": "https://schema.org", "@type": "Service", "@id": SITE + "/programs#" + cid, "name": name, "serviceType": "Martial arts classes",
            "description": desc, "provider": {"@id": SITE + "/#school"}, "areaServed": "Kingsville, Ontario",
            "offers": {"@type": "Offer", "name": "First two classes free", "price": "0", "priceCurrency": "CAD"}}

def events():
    """Weekly classes as Event series so answer engines can quote day, time and age."""
    DAYS = {"Monday": "MO", "Tuesday": "TU", "Wednesday": "WE", "Thursday": "TH", "Friday": "FR"}
    out = []
    for day, classes in SCHED:
        for t, name, who, tags in classes:
            a, b = rng(t)
            out.append({"@type": "Schedule", "name": f"{name} ({who})", "byDay": f"https://schema.org/{day}",
                        "startTime": f"{a//60:02d}:{a%60:02d}", "endTime": f"{b//60:02d}:{b%60:02d}", "repeatFrequency": "P1W", "scheduleTimezone": "America/Toronto"})
    return {"@context": "https://schema.org", "@type": "EventSeries", "name": "Weekly classes at Seng's Martial Arts", "location": {"@id": SITE + "/#school"},
            "organizer": {"@id": SITE + "/#school"}, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventSchedule": out}

def write(name, body):
    with open(os.path.join(OUT, name), "w") as f: f.write(body)

# ---------- pages ----------
def index():
    p = head("Seng's Martial Arts | Jiu Jitsu and Karate in Kingsville, Ontario",
             "Family-owned martial arts school in Kingsville, Ontario for 25 years. Brazilian jiu jitsu, karate and MMA for kids from age 5 and adults. First two classes free.",
             "/", [SCHOOL, TEAM, FAQLD])
    p += header("index.html")
    glance = ["25 years in business", "Kingsville, Ontario", "Brazilian Jiu Jitsu", "Karate", "Mixed Martial Arts", "5.0 stars on Google", "Kids from age 5", "First two classes free"]
    gl = "".join(f"<li>{g}</li>" for g in glance)
    p += f'''<section class="hero" aria-label="Seng's Martial Arts, Kingsville">
  <img src="images/class-live.jpg" alt="The adult jiu jitsu class at Seng's, around twenty-five students rolling in gis across the red and grey mat, under the Ape Jiu Jitsu crest and the round timer." fetchpriority="high">
  <div class="wrap">
    <p class="eyebrow">Brazilian jiu jitsu · Karate · MMA <span style="opacity:.5">/</span> Kingsville, Ontario</p>
    <h1><span class="name" style="display:block">Seng's Martial Arts School</span>Family owned and operated for twenty-five years.</h1>
    <div class="cta"><a class="pill" href="#trial" data-book>Inquire about classes</a><a class="pill" href="programs.html#schedule">See the schedule</a></div>
  </div>
</section>
<section class="glance" aria-label="Seng's Martial Arts at a glance"><ul>{gl}{gl.replace("<li>", '<li aria-hidden="true">')}</ul></section>

<section class="sec"><div class="wrap">
  <p class="eyebrow">Everyone on the mat</p>
  <h2 class="h2" style="max-width:15ch">This is the room. These are the people in it.</h2>
  <figure class="figure" style="margin:48px 0 0"><img src="images/team-2026.jpg" alt="Around forty students and coaches of Seng's Martial Arts together on the mat in three rows, wearing white, blue, grey and black gis, under the Ape Jiu Jitsu crest on the wall." loading="lazy" width="1600" height="600">
  <figcaption class="figcap"><span>Seng's Martial Arts · 47 Pearl St East</span><span>White belt to black belt</span></figcaption></figure>
  <blockquote class="quote">“A great environment filled with knowledgeable instructors and fellow students that enjoy helping you improve.”<cite>T.M. · Google review</cite></blockquote>
</div></section>

<section class="sec light" id="programs"><div class="wrap">
  <div class="rule"></div>
  <div class="head2"><h2 class="h2" style="font-size:clamp(40px,5vw,64px)">Programs</h2><p class="mute">Three programs, one mat, and classes split by age from five years old up. Nobody here does only one thing.</p></div>
  <div class="cards">
    <a class="card" href="programs.html#jiu-jitsu"><img src="images/card-bjj.jpg" alt="Two men in gis grappling on the mat, one working from open guard." loading="lazy"><div><h3>Brazilian Jiu Jitsu <span aria-hidden="true">→</span></h3><p>Gi and no-gi, from age five to adults. Warm-up, drilling, then live rolling.</p><span>Learn more</span></div></a>
    <a class="card" href="programs.html#karate"><img src="images/card-karate.jpg" alt="A karateka in a white gi holding a close guard, both fists up." loading="lazy"><div><h3>Karate <span aria-hidden="true">→</span></h3><p>The style the school was built on. Close-in technique, ages five to fourteen.</p><span>Learn more</span></div></a>
    <a class="card" href="programs.html#mma"><img src="images/card-mma.jpg" alt="A fighter in gloves and shin pads landing a high kick on a coach holding pads." loading="lazy"><div><h3>Mixed Martial Arts <span aria-hidden="true">→</span></h3><p>Striking and grappling, standing and on the ground. Friday nights, adults.</p><span>Learn more</span></div></a>
  </div>
  <a class="pill more" href="programs.html">Every class, and who it is for</a>
</div></section>

<section class="sec"><div class="wrap split">
  <img src="images/kids-medals.jpg" alt="Nineteen children from Seng's in blue, black and purple gis, gathered under the Ape Jiu Jitsu crest, most of them wearing Windsor Open medals." loading="lazy">
  <div>
    <p class="eyebrow">Kids from age five</p>
    <h2 class="h2">Your kid will not be the smallest one here.</h2>
    <p class="mute" style="margin-top:22px">Classes are split by age, not thrown together. Jiu jitsu and karate both run 5 to 7, 8 to 10, and 11 to 14. Your six year old trains with other six year olds.</p>
    <p class="mute">The ones who want to compete go to tournaments like the Windsor Open and come home with medals. The ones who do not, do not. Both are fine, and nobody here confuses the two.</p>
    <a class="link" href="kids.html">Kids classes, ages and times</a>
  </div>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap">
  <p class="eyebrow">Who's on the mat</p>
  <h2 class="h2" style="max-width:14ch">You will not be the only woman here.</h2>
  <div class="two" style="margin-top:44px"><img src="images/women-01.jpg" alt="Fifteen women from Seng's gathered together on the mat under the Ape Jiu Jitsu crest, one of them holding a baby." loading="lazy"><img src="images/women-02.jpg" alt="Thirteen women and girls from Seng's kneeling and standing together on the mat under the Ape Jiu Jitsu crest." loading="lazy"></div>
  <p class="mute" style="max-width:62ch;margin-top:28px">The adults all train in the same class. On the mat, women mostly pair up with each other, so your first roll is not a stranger twice your size. Some weekends and holidays there is a women's only open mat, though it moves around and there is no fixed schedule for it.</p>
</div></section>

<section class="sec" id="family" style="border-top:1px solid var(--line)"><div class="wrap">
  <p class="eyebrow">Who teaches</p>
  <h2 class="h2" style="margin-bottom:48px">Meet our coaches.</h2>
  <div class="coaches">{coaches_html()}</div>
</div></section>

<section class="sec" id="hours" style="border-top:1px solid var(--line)"><div class="wrap split" style="align-items:start">
  <div><p class="eyebrow">When</p><h2 class="h2">After work. After school.</h2>
  <p class="mute" style="margin-top:22px;max-width:44ch">This is an evening school. Nothing happens here at eleven in the morning. It happens when Kingsville is done for the day, which is the only time most people can actually train.</p></div>
  <div><dl class="hours"><div><dt>Monday to Friday</dt><dd>5:00pm to 9:00pm</dd></div><div><dt>Saturday</dt><dd>Team competition class (invite only)</dd></div><div><dt>Sunday</dt><dd>Closed</dd></div></dl>
  <p class="mute" style="margin-top:22px">Every class, split by age, is on the <a class="link" href="programs.html#schedule">schedule</a>. Kids start at five years old. If you are not sure which night suits you, call and the team will tell you.</p></div>
</div></section>

<section class="sec" id="reviews" style="border-top:1px solid var(--line)"><div class="wrap">
  <div class="head2" style="align-items:flex-end"><div><p class="eyebrow">Word of mouth</p><h2 class="h2">What parents and students say.</h2>
  <p class="score"><b>5.0</b><span class="stars" aria-hidden="true">★★★★★</span><span class="mute">24 Google reviews</span></p></div>
  <a class="pill" href="https://maps.google.com/?cid=2914232886142917717">Read them on Google</a></div>
  <div class="reviews">{reviews_html()}</div>
</div></section>

<section class="sec faq" id="faq" style="border-top:1px solid var(--line)"><div class="wrap split" style="align-items:start">
  <div><p class="eyebrow">Your first night</p><h2 class="h2">Nobody is going to throw you in.</h2></div>
  <div>{faq_html(FAQ)}</div>
</div></section>
{TRIAL}
'''
    p += footer()
    write("index.html", p)

PROG = [
 ("jiu-jitsu", "Brazilian Jiu Jitsu", "Competes as Ape Jiu Jitsu",
  ["Learning the basic movements and skills that are essential to progressing in jiu jitsu and establishing a balanced game. Classes are warm-up, stretch, and drilling submissions, sweeps and escapes, then live sparring at the end.", "A gi is required, in white, black or blue."],
  "card-bjj", "Two men in gis grappling on the mat, one working from open guard.",
  [("Ages 5 to 7", "Mon, Wed / 5:45 to 6:30pm", "Ages 5 to 7"), ("Ages 8 to 10", "Mon, Wed / 6:30 to 7:15pm", "Ages 8 to 10"), ("Ages 11 to 14", "Mon, Wed / 7:15 to 8:00pm", "Ages 11 to 14"),
   ("Adults, gi", "Mon, Wed / 8:00 to 9:00pm", None), ("Ages 5 to 7", "Tue, Thu / 5:00 to 5:45pm", "Ages 5 to 7"), ("Adults, no-gi", "Tue, Thu / 8:00 to 9:00pm", None),
   ("Gi fundamentals, 14 and up", "Fri / 5:00 to 5:45pm", None), ("Adults, no-gi open mat", "Fri / 6:45 to 7:45pm", None)]),
 ("karate", "Karate", "The style the school was built on",
  ["Isshinryu's main goal is to perfect oneself through physical and mental development. As students learn they acquire self-confidence, serenity, and humility. It favours close-in technique that works at real distance over high, flashy kicks.", "Chad holds Ni Dan. Kelsie holds a black belt in the same style."],
  "card-karate", "A karateka in a white gi holding a close guard, both fists up.",
  [("Ages 5 to 7", "Tue, Thu / 5:45 to 6:30pm", "Ages 5 to 7"), ("Ages 8 to 10", "Tue, Thu / 6:30 to 7:15pm", "Ages 8 to 10"), ("Ages 11 to 14", "Tue, Thu / 7:15 to 8:00pm", "Ages 11 to 14")]),
 ("mma", "Mixed Martial Arts", "Adults",
  ["A full-contact combat sport that allows both striking and grappling, standing and on the ground, using techniques from other combat sports and martial arts. You do not start here. You end up here.", "One night a week, and it borrows from both other rooms."],
  "card-mma", "A fighter in gloves and shin pads landing a high kick on a coach holding pads.",
  [("Kickboxing / MMA, adults", "Fri / 5:45 to 6:45pm", None)]),
]

def classes_html(rows, prog):
    out = ""
    for who, when, wl in rows:
        extra = f' <a data-waitlist="{E(wl)}" href="index.html#trial">Class full? Join the waitlist</a>' if wl else ""
        out += f'<li><span>{E(who)}</span><span>{E(when)}{extra}</span></li>'
    return out

def programs():
    lds = [crumbs("Programs and schedule", "/programs"), events()] + [course(cid, n + " in Kingsville", " ".join(d)) for cid, n, _, d, *_ in PROG]
    p = head("Martial Arts Programs and Class Schedule in Kingsville, Ontario | Seng's",
             "Every class at Seng's Martial Arts in Kingsville: kids jiu jitsu and karate for ages 5 to 14, adult gi and no-gi jiu jitsu, and Friday MMA. Monday to Friday, 5 to 9pm.",
             "/programs", lds)
    p += header("programs.html#schedule")
    p += f'''<section class="hero" style="min-height:64vh"><img src="images/the-room.jpg" alt="The training room at Seng's Martial Arts, red and grey mats under the Ape Jiu Jitsu crest." fetchpriority="high">
  <div class="wrap"><p class="eyebrow">47 Pearl St East · Five until nine</p><h1 style="max-width:14ch">Every class, and who it is for.</h1>
  <p style="max-width:52ch;color:#d8d0c6;margin-top:22px">Kids start at five years old. Adults train in the evening after work. The first two classes are free, so the honest way to pick a class is to come and stand in one.</p></div></section>

<section class="sec" id="schedule"><div class="wrap">
  <p class="eyebrow">The week</p>
  <h2 class="h2" style="max-width:12ch">Five nights, five until nine.</h2>
  <p class="mute" style="max-width:44ch;margin:22px 0 40px">Every class the school runs, laid out on the evening it actually happens. Taller block, longer class.</p>
  {week_grid()}
  {day_list()}
  <ul class="legend"><li><i style="background:var(--bjj)"></i>Brazilian Jiu Jitsu</li><li><i style="background:var(--kar)"></i>Karate</li><li><i style="background:var(--mma)"></i>Mixed Martial Arts</li></ul>
  <p class="mute" style="margin-top:14px">And Saturday: Team competition class (invite only).</p>
</div></section>

<section class="sec" id="book" style="border-top:1px solid var(--line)"><div class="wrap">
  <p class="eyebrow">Live schedule</p>
  <h2 class="h2" style="max-width:16ch">Book a class, or get on the waitlist.</h2>
  <p class="mute" style="max-width:56ch;margin:22px 0 32px">This is the school's own booking calendar. If a class is full, join its waitlist and you are moved in automatically when a spot opens.</p>
  <div class="pp" data-pp-calendar><p class="missing">The live booking calendar shows here once the school's PushPress address is added. Until then, <a class="link" href="index.html#trial" data-book>send an inquiry</a> or call <a class="link" href="tel:+15193245307">(519) 324-5307</a>.</p></div>
</div></section>
'''
    for cid, name, sub, desc, im, alt, rows in PROG:
        p += f'''<section id="{cid}"><div class="wrap prog">
  <div><h2 class="h2">{name}</h2><p class="sub">{E(sub)}</p>{"".join(f'<p class="mute">{E(x)}</p>' for x in desc)}<img src="images/{IMG[im]}" alt="{E(alt)}" loading="lazy"></div>
  <div><h3 class="h3">Classes</h3><ul class="classes">{classes_html(rows, name)}</ul><a class="pill" href="index.html#trial" data-book>Try {name} free</a></div>
</div></section>
'''
    p += '''<section class="sec" style="border-top:1px solid var(--line)"><div class="wrap">
  <h2 class="h2">Not on the regular timetable.</h2>
  <p class="mute" style="max-width:56ch;margin:22px 0 36px">Students who want to compete train with the <a class="link" href="ape-jiu-jitsu.html">Ape Jiu Jitsu</a> team and travel to tournaments. Nobody has to. Most students never enter one.</p>
  <figure class="figure" style="margin:0"><img src="images/team-medals.jpg" alt="The Ape Jiu Jitsu team, children through adults, standing together under the crest in blue, black and white gis, wearing Windsor Open medals." loading="lazy"><figcaption class="figcap"><span>The team back from the Windsor Open</span></figcaption></figure>
  <dl class="hours" style="margin-top:36px"><div><dt>Team competition class</dt><dd>Saturday · Invite only</dd></div><div><dt>Competition prep camps</dt><dd>Eight weeks · Invite only</dd></div></dl>
</div></section>
<section class="sec" style="border-top:1px solid var(--line)"><div class="wrap head2" style="align-items:center;margin:0">
  <div><h2 class="h2">Still not sure which night?</h2><p class="mute">Call the school and the team will tell you straight.</p></div>
  <div style="display:flex;gap:12px;flex-wrap:wrap"><a class="pill solid" href="index.html#trial" data-book>Inquire about classes</a><a class="pill" href="tel:+15193245307">(519) 324-5307</a></div>
</div></section>
'''
    p += footer()
    write("programs.html", p)

def kids():
    KF = [FAQ[1], FAQ[2],
          ("Do kids have to compete?", "No. Kids who want to compete go to tournaments like the Windsor Open with the Ape Jiu Jitsu team. Most never enter one."),
          FAQ[5]]
    kf_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in KF]}
    lds = [crumbs("Kids classes", "/kids"), course("kids", "Kids martial arts classes in Kingsville (ages 5 to 14)", "Brazilian jiu jitsu and Isshin-ryu karate for kids, split into ages 5 to 7, 8 to 10 and 11 to 14."), kf_ld]
    p = head("Kids Martial Arts in Kingsville, Ages 5 to 14 | Jiu Jitsu and Karate | Seng's",
             "Kids jiu jitsu and karate in Kingsville, Ontario, split by age: 5 to 7, 8 to 10 and 11 to 14. Weeknights after school. First two classes free.",
             "/kids", lds)
    p += header("kids.html")
    rows = [("Ages 5 to 7", [("Jiu jitsu", "Mon, Wed 5:45 to 6:30pm · Tue, Thu 5:00 to 5:45pm"), ("Karate", "Tue, Thu 5:45 to 6:30pm")]),
            ("Ages 8 to 10", [("Jiu jitsu", "Mon, Wed 6:30 to 7:15pm"), ("Karate", "Tue, Thu 6:30 to 7:15pm")]),
            ("Ages 11 to 14", [("Jiu jitsu", "Mon, Wed 7:15 to 8:00pm"), ("Karate", "Tue, Thu 7:15 to 8:00pm")])]
    grp = ""
    for g, cl in rows:
        grp += f'<div class="prog" style="grid-template-columns:1fr 2fr;padding:40px 0"><h3 class="h3">{g}</h3><ul class="classes" style="margin:0">' + "".join(f'<li><span>{a}</span><span class="mute">{b}</span></li>' for a, b in cl) + f'<li><span></span><span><a data-waitlist="{g}" href="index.html#trial">Class full? Join the waitlist</a></span></li></ul></div>'
    p += f'''<section class="hero" style="min-height:64vh"><img src="images/kids-medals.jpg" alt="Nineteen children from Seng's in blue, black and purple gis under the Ape Jiu Jitsu crest, most wearing Windsor Open medals." fetchpriority="high">
  <div class="wrap"><p class="eyebrow">Kids from age five · Kingsville, Ontario</p><h1 style="max-width:14ch">Your kid will not be the smallest one here.</h1>
  <div class="cta"><a class="pill" href="index.html#trial" data-book>Book two free classes</a><a class="pill" href="#groups">Ages and times</a></div></div></section>
<section class="sec"><div class="wrap split" style="align-items:start">
  <div><p class="eyebrow">Split by age</p><h2 class="h2">Six year olds train with six year olds.</h2></div>
  <div><p class="mute">Classes are split by age, not thrown together. Jiu jitsu and karate both run 5 to 7, 8 to 10, and 11 to 14, on weeknights after school.</p>
  <p class="mute">The ones who want to compete go to tournaments like the Windsor Open and come home with medals. The ones who do not, do not. Both are fine, and nobody here confuses the two.</p>
  <blockquote class="quote" style="margin-top:32px">“Sensei Chad is excellent with the children, enforcing discipline and self control while maintaining a fun atmosphere.”<cite>Michael B. · Google review</cite></blockquote></div>
</div></section>
<section class="sec" id="groups" style="border-top:1px solid var(--line);padding-bottom:40px"><div class="wrap"><p class="eyebrow">Ages and times</p><h2 class="h2">Find your child's class.</h2>{grp}</div></section>
<section class="sec faq" style="border-top:1px solid var(--line)"><div class="wrap split" style="align-items:start"><div><p class="eyebrow">Parents ask</p><h2 class="h2">Before the first class.</h2></div><div>{faq_html(KF)}</div></div></section>
{TRIAL}
'''
    p += footer()
    write("kids.html", p)

def ape():
    lds = [crumbs("Ape Jiu Jitsu", "/ape-jiu-jitsu"), TEAM]
    p = head("Ape Jiu Jitsu | Brazilian Jiu Jitsu Team in Kingsville, Ontario | Seng's",
             "Ape Jiu Jitsu is the Brazilian jiu jitsu program and competition team at Seng's Martial Arts in Kingsville, Ontario. Gi and no-gi classes for kids and adults.",
             "/ape-jiu-jitsu", lds)
    p += header("ape-jiu-jitsu.html")
    p += f'''<section class="hero" style="min-height:64vh"><img src="images/team-medals.jpg" alt="The Ape Jiu Jitsu team, children through adults, under the crest wearing Windsor Open medals." fetchpriority="high">
  <div class="wrap"><p class="eyebrow">Brazilian jiu jitsu · Seng's Martial Arts</p><h1 style="max-width:14ch">Ape Jiu Jitsu</h1>
  <p style="max-width:52ch;color:#d8d0c6;margin-top:22px">The jiu jitsu program at Seng's Martial Arts in Kingsville, and the name the team competes under.</p>
  <div class="cta"><a class="pill" href="index.html#trial" data-book>Try jiu jitsu free</a><a class="pill" href="programs.html#jiu-jitsu">Jiu jitsu classes</a></div></div></section>
<section class="sec"><div class="wrap split">
  <img src="images/ape-crest.jpg" alt="The Ape Jiu Jitsu crest on the training room wall." loading="lazy" style="max-width:420px;border-radius:50%">
  <div><p class="eyebrow">Who we are</p><h2 class="h2">Same mat, same coaches.</h2>
  <p class="mute" style="margin-top:22px">Ape Jiu Jitsu is not a separate gym. Every jiu jitsu class at Seng's, kids and adults, gi and no-gi, is Ape Jiu Jitsu. It is taught by head coach Chad Seng and black belt Darian Primeau, with Kelsie Parish.</p>
  <p class="mute">Students who want to compete train with the team and travel to tournaments like the Windsor Open. Nobody has to. Most students never enter one.</p></div>
</div></section>
<section class="sec" id="results" style="border-top:1px solid var(--line)"><div class="wrap">
  <p class="eyebrow">Competition team</p><h2 class="h2">Not on the regular timetable.</h2>
  <dl class="hours" style="margin-top:36px;max-width:720px"><div><dt>Team competition class</dt><dd>Saturday · Invite only</dd></div><div><dt>Competition prep camps</dt><dd>Eight weeks · Invite only</dd></div></dl>
  <p class="mute" style="margin-top:24px">Results and tournament photos are posted on <a class="link" href="https://www.instagram.com/ape.bjj/">Instagram</a> and <a class="link" href="https://www.facebook.com/profile.php?id=100070638803691">Facebook</a>.</p>
</div></section>
<section class="sec" style="border-top:1px solid var(--line)"><div class="wrap">
  <p class="eyebrow">Train with the team</p><h2 class="h2">Jiu jitsu classes</h2>
  <ul class="classes" style="max-width:760px;margin-top:28px">{classes_html(PROG[0][6], "jiu jitsu")}</ul>
  <a class="pill" href="programs.html#schedule">Full schedule</a>
</div></section>
'''
    p += footer()
    write("ape-jiu-jitsu.html", p)

def extras():
    os.makedirs(OUT + "/css", exist_ok=True); os.makedirs(OUT + "/js", exist_ok=True); os.makedirs(OUT + "/images", exist_ok=True)
    shutil.copy(SRC + "/site.css", OUT + "/css/site.css")
    shutil.copy(SRC + "/site.js", OUT + "/js/site.js")
    if THEME != "classic": shutil.copy(SRC + "/fight.css", OUT + "/css/fight.css")
    shutil.copy("/home/claude/sengs-site/js/config.js", OUT + "/js/config.js")
    for k, f in IMG.items():
        shutil.copy("/home/claude/sengs-img/" + f, OUT + "/images/" + f)
    llms = open("/home/claude/sengs-site/llms.txt").read()
    llms = llms.replace(" Recent result: Pan Am gold.", "").split("## Pages")[0]
    llms += """## Pages
- [Home](https://sengsmma.ca/)
- [Programs and class schedule](https://sengsmma.ca/programs)
- [Kids classes, ages 5 to 14](https://sengsmma.ca/kids)
- [Ape Jiu Jitsu](https://sengsmma.ca/ape-jiu-jitsu)
- [Book a free class](https://sengsmma.ca/#trial)
"""
    write("llms.txt", llms)
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: https://sengsmma.ca/sitemap.xml\n")
    urls = ["/", "/programs", "/kids", "/ape-jiu-jitsu", "/privacy", "/terms"]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>2026-12-11</lastmod></url>\n" for u in urls) + "</urlset>\n")
    write("vercel.json", json.dumps({"cleanUrls": True, "trailingSlash": False, "redirects": [
        {"source": "/schedule", "destination": "/programs#schedule", "permanent": True},
        {"source": "/kids-classes", "destination": "/kids", "permanent": True},
        {"source": "/ape", "destination": "/ape-jiu-jitsu", "permanent": True}]}, indent=2) + "\n")

os.makedirs(OUT, exist_ok=True)
extras(); index(); programs(); kids(); ape()
print("built", sorted(os.listdir(OUT)))
