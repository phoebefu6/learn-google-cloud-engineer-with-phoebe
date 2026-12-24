"""Build the course home page. Run from the repo root."""
import json
import re
from pathlib import Path

from kit import SLUG, SOCIAL_IMAGE, URL, fig, rect, txt

DONOR_CSS = Path("materials/home.css").read_text()
LEVELS = {"🟢": ("#34D399", "easy start"), "🟡": ("#FBBF24", "building up"), "🟠": ("#FB923C", "challenging"), "🔴": ("#F87171", "hardest")}
SESSIONS = [
    ("01-a-project-you-can-afford-to-break.html", "🧯", "A project you can afford to break", "Make a project, set a budget alert and a spend cap, and see which costs a cap would not stop.", "Budget + cap",
     "A safe\nproject", ["Projects and billing", "Alert or spend cap", "What idle things cost"]),
    ("02-ship-it-then-take-it-back.html", "🚢", "Ship it, then take it back", "Put a small service online, release a new version to a few visitors, then roll it back.", "Cloud Run",
     "Ship and\nroll back", ["One command to deploy", "Moving visitors", "Small first releases"]),
    ("03-who-is-this-service.html", "🪪", "Who is this service?", "Give the service its own identity with one permission, and close the door to strangers. No key files.", "Identity",
     "Service\nidentity", ["Who runs, who calls", "No key files", "Least permission"]),
    ("04-reach-the-private-data.html", "🔒", "Reach the private data", "Connect to a Postgres database that has no public address, break the connection, and repair it.", "Private network",
     "Private\ndata", ["No public address", "Silence or a clear no", "Address ranges"]),
    ("05-same-container-different-home.html", "🏠", "Same container, different home", "Run the same container on Kubernetes, compare the work and the cost, then delete the cluster.", "Kubernetes",
     "Two homes", ["Three homes compared", "State a wish", "Pay per visit or ready"]),
    ("06-it-broke-find-it-fix-it.html", "🔎", "It broke. Find it, fix it, tear it down", "Find three planted faults from the logs, fix each one, then shut the whole project down.", "Logs + alerts",
     "Find it,\nfix it", ["Alert, metrics, logs", "Ask who fails", "Shut it all down"]),
]


def level(file):
    return LEVELS[re.search(r'chip level">(\S)', Path("courses", file).read_text())[1]]


def session_card(i, s):
    file, icon, title, blurb, tag = s[:5]
    start = '<span class="pill amber">▶ Start here</span>' if i == 1 else ""
    return f'''      <a class="course-card" href="courses/{file}" style="--diff:{level(file)[0]}">
        <span class="cicon">{icon}</span>
        <span class="cnum">Session {i} · {level(file)[1]}</span>
        <h3>{title}</h3>
        <p>{blurb}</p>
        <span class="meta">{start}<span class="pill light">{tag}</span></span>
      </a>'''


g = '<g filter="url(#homeSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
g += '<rect x="230" y="50" width="602" height="270" rx="14" fill="#FCFEFC" stroke="#137333"/>'
g += rect(18, 142, 150, 64) + rect(290, 142, 190, 64, "#E6F4EA") + rect(290, 244, 190, 56, "#E6F4EA")
g += rect(612, 82, 196, 56, "#FEF7E0") + rect(612, 163, 196, 56, "#FEF7E0") + rect(612, 244, 196, 56)
g += "".join(f'<path d="{d}" marker-end="url(#homeAr)"/>' for d in ("M170 174 L284 174", "M482 158 L606 114", "M482 174 L606 189", "M482 192 L606 264"))
g += '<path d="M385 208 L385 240" stroke-dasharray="5 6"/></g>'
g += txt("homeG", 250, 74, "Session 1: a project with an alert and a spend cap")
for x, y, t1, t2 in [(93, 170, "Technician", "asks for a part"), (385, 170, "Part Finder", "sessions 2 and 3"), (385, 268, "Same container", "session 5: Kubernetes"),
                     (710, 106, "Private stock file", "session 3"), (710, 187, "Private database", "session 4"), (710, 268, "Logs and an alert", "session 6")]:
    g += txt("homeH", x, y, t1, True) + txt("homeS", x, y + 19, t2, True)
picture = fig("home", 850, 336, "A technician asks Part Finder for a part. Part Finder runs inside a project with an alert and a spend cap, made in session 1. Sessions 2 and 3 release it and give it an identity. It reads a private stock file in session 3 and a private database in session 4. Session 5 runs the same container on Kubernetes. Session 6 adds logs and an alert.", g, "one small system, and the session that adds each piece")

data = {"title": "Google Cloud\nEngineer", "centerColor": "#0D4F22", "sessions": [
    {"label": s[5], "href": f"courses/{s[0]}", "color": level(s[0])[0],
     "concepts": [{"label": c, "href": f"courses/{s[0]}#part-{n}"} for n, c in enumerate(s[6], 1)]} for s in SESSIONS]}
seen = dict.fromkeys(level(s[0]) for s in SESSIONS)
legend = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for c, n in seen)


def route(name, *ns):
    links = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{SESSIONS[n - 1][0]}">{n}</a>' for n in ns)
    return f'      <div class="path"><b>{name}</b>{links}</div>'


desc = "Six hands-on sessions in your own Google Cloud account. Release one small service, protect it, connect private data, break it, fix it, and shut it all down."
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Google Cloud Engineer: Hands-On - learn with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/">
{SOCIAL_IMAGE}
<!-- social:end -->
<title>Google Cloud Engineer: Hands-On with Phoebe</title>
<link rel="stylesheet" href="assets/style.css?v=1">
<style>
{DONOR_CSS}</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Learn Google Cloud Engineer with Phoebe</div>
    <h1>Run one small service on Google Cloud, <span class="accent">start to finish</span></h1>
    <p class="sub">Six sessions in your own account. You release a service, protect it, connect it to private data, break it, find out why, and shut it all down. Every lab ends with a script that checks your work.</p>
    <div class="stats-row">
      <div class="stat"><b>6</b><span>sessions</span></div>
      <div class="stat"><b>45</b><span>minutes each, plus waiting</span></div>
      <div class="stat"><b>1</b><span>service, from start to shutdown</span></div>
      <div class="stat"><b>3</b><span>faults to find yourself</span></div>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section" id="build">
    <div class="paths">
      <h2>What you build</h2>
      <p class="plede">Pellworth Parts, a constructed example, sells spare parts. Its technicians ask from the site: is this part in stock, and when can it arrive? You run the service that answers them.</p>
    </div>
    {picture}
  </section>

  <section class="section" id="sessions">
    <div class="paths" style="margin-top:0">
      <h2>The six sessions</h2>
      <p class="plede">Take them in order. Each lab starts from the service you left running in the one before.</p>
    </div>
    <div class="course-grid">
{chr(10).join(session_card(i, s) for i, s in enumerate(SESSIONS, 1))}
    </div>
    <div class="diff-legend">{legend}</div>
  </section>

  <section class="section" id="before">
    <div class="paths" style="margin-top:0">
      <h2>Before you start</h2>
    </div>
    <div class="callout win"><p><strong>This uses real money, in small amounts.</strong> Each lab should cost a few US cents if you finish it in one sitting. Sessions 4 and 5 create a database and a cluster that keep charging until you delete them, and a spend cap will not stop them. Both labs end by deleting them, with a check that proves it.</p></div>
    <div class="callout tip"><p><strong>What you need.</strong> A personal Google account, a payment card for Google Cloud billing, and a browser. Everything runs in Cloud Shell, so there is nothing to install. Use a personal account, not your employer's.</p></div>
    <div class="callout tip"><p><strong>What helps.</strong> Know what a command line is and how to read a little Python. You copy the commands, so you do not need to write any from memory.</p></div>
    <div class="callout tip"><p><strong>For the Associate Cloud Engineer exam.</strong> The labs practise many of its skills: projects and billing, deploying, permissions, networks and operations. They do not cover the whole exam, and Google does not endorse this course. Prices were read on 24 December 2026, so check them before you start.</p></div>
  </section>

  <section class="section" id="paths">
    <div class="paths" style="margin-top:0">
      <h2>Choose your path</h2>
      <p class="plede">The labs build on each other. If you only want to read, start anywhere.</p>
{route("🛠️ Do every lab", 1, 2, 3, 4, 5, 6)}
{route("📖 Read about safety and access", 1, 3, 4)}
{route("📖 Read about releases and faults", 2, 5, 6)}
    </div>
  </section>

  <section class="section mm-section" id="map">
    <h2>The knowledge map 🧠</h2>
    <p class="mm-lede">The whole course at a glance. Hover over a session to see its ideas, and click any box to go there.</p>
    <div class="mm-wrap"><div id="mindmap"></div></div>
  </section>

  <footer class="pagefoot">
    <span>{SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
  </footer>

</main>

<script>
window.MINDMAP_DATA = {json.dumps(data, ensure_ascii=False)};
</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js?v=1"></script>
</body>
</html>
'''
assert not re.search("[\u2013\u2014]", page)
assert all(f'id="part-{n}"' in Path("courses", s[0]).read_text() for s in SESSIONS for n in (1, 2, 3))
Path("index.html").write_text(page)
print("built index.html", len(page))
