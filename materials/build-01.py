"""Build session 1 so the page and labs/01-project/check.sh can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

check = Path("labs/01-project/check.sh").read_text().rstrip("\n")

a = '<g filter="url(#g1aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
a += rect(30, 70, 210, 100, "#E6F4EA") + rect(320, 70, 210, 100, "#FEF7E0") + rect(610, 70, 210, 100, "#E6F4EA")
a += '<path d="M242 120 L314 120" marker-end="url(#g1aAr)"/><path d="M532 120 L604 120" marker-end="url(#g1aAr)"/>'
a += '<path d="M715 172 L715 214" marker-end="url(#g1aAr)"/>' + rect(610, 218, 210, 54) + '</g>'
a += txt("g1aH", 30, 36, "THREE SWITCHES, IN THIS ORDER")
for x, t1, l1, l2 in [(135, "1 · Project", "a box with its own name,", "owns everything inside"),
                      (425, "2 · Billing link", "which account pays for", "this box"),
                      (715, "3 · API", "one switch per product,", "off until you ask")]:
    a += txt("g1aH", x, 100, t1, True) + txt("g1aS", x, 124, l1, True) + txt("g1aS", x, 142, l2, True)
a += txt("g1aH", 715, 250, "Now Cloud Run can start", True)
a += txt("g1aS", 30, 232, "Miss switch 2 and paid products refuse to start.")
a += txt("g1aS", 30, 254, "Miss switch 3 and the command fails with an API error.")
fig_a = fig("g1a", 850, 296, "Three switches in order. A project owns everything inside it. A billing link says which account pays. An API is switched on per product. Only then can Cloud Run start.", a, "most first-day errors are one of these three switches")

b = '<g filter="url(#g1bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
for ox in (50, 470):
    b += f'<path d="M{ox} 60 L{ox} 260 L{ox+330} 260"/><path d="M{ox} 130 L{ox+330} 130" stroke="#6B4A00" stroke-dasharray="7 7"/>'
b += '<path d="M50 256 C130 250 170 190 230 130 S330 80 372 66" stroke="#137333" stroke-width="4"/>'
b += '<path d="M470 256 C550 250 590 190 650 130 C660 121 668 116 680 114 L794 114" stroke="#137333" stroke-width="4"/>'
b += '<circle cx="230" cy="130" r="8" fill="#FBBC04"/><circle cx="650" cy="130" r="8" fill="#FBBC04"/></g>'
b += txt("g1bH", 50, 36, "BUDGET ALERT") + txt("g1bH", 470, 36, "SPEND CAP")
b += txt("g1bG", 60, 120, "your amount") + txt("g1bG", 480, 120, "your amount")
b += txt("g1bS", 246, 158, "email sent here,") + txt("g1bS", 246, 176, "spending carries on")
b += txt("g1bS", 666, 158, "new use pauses,") + txt("g1bS", 666, 176, "after a short delay")
b += txt("g1bS", 50, 284, "days in the month") + txt("g1bS", 470, 284, "days in the month")
fig_b = fig("g1b", 850, 302, "Two spending curves. With a budget alert an email is sent when spending crosses the amount, and spending carries on. With a spend cap new use pauses shortly after the amount is crossed.", b, "an alert tells you, a cap stops new use; the small overshoot is real and is billed")

install = "cat > ~/pellworth/check.sh <<'END_OF_CHECK'\n" + check + "\nEND_OF_CHECK\nbash ~/pellworth/check.sh"

steps = "".join([
    step("<strong>Open the terminal, as the right person.</strong> In a browser profile signed in to your personal Google account, open <a href=\"https://shell.cloud.google.com\">shell.cloud.google.com</a>. Run this and click <strong>Authorize</strong> if asked. The starred account must be your personal one. If it is a work account, stop and switch profile.",
         box("Who am I?", "gcloud auth list")),
    step("<strong>Create the project.</strong> A project ID is unique across all of Google Cloud and can never be changed or reused, so this adds six random characters. The ID goes into a small file called <code>env.sh</code>, because Cloud Shell forgets its settings between sessions.",
         box("Create the project", '''mkdir -p ~/pellworth && cd ~/pellworth
[ -f env.sh ] || cat > env.sh <<EOF
export PROJECT_ID=pellworth-lab-$(openssl rand -hex 3)
export REGION=asia-southeast1
EOF
source env.sh
gcloud projects create "$PROJECT_ID" --name="Pellworth Lab"
gcloud config set project "$PROJECT_ID"''')),
    step("<strong>Link billing.</strong> List your billing accounts first. Copy the <code>ACCOUNT_ID</code> of the personal one that is <code>OPEN: True</code>. If the list is empty, create one in the <a href=\"https://console.cloud.google.com/billing\">billing console</a> and come back.",
         box("Find the account", "gcloud billing accounts list"),
         box("Edit this line, then run it", "BILLING_ACCOUNT=XXXXXX-XXXXXX-XXXXXX"),
         box("Save it and link", '''echo "export BILLING_ACCOUNT=$BILLING_ACCOUNT" >> ~/pellworth/env.sh
gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ACCOUNT"''')),
    step("<strong>Switch on four APIs and pick a home region.</strong> Cloud Run runs the service, Cloud Build makes the container, Artifact Registry stores it, and the budgets API lets you read your own limits. This can take a minute or two.",
         box("APIs and region", '''gcloud services enable run.googleapis.com cloudbuild.googleapis.com \\
  artifactregistry.googleapis.com billingbudgets.googleapis.com
gcloud config set run/region "$REGION"''')),
    step("<strong>Set the alert.</strong> About eight US dollars a month, for this project only. The number is in your billing currency, so change the 8 if that is not dollars. <code>exclude-all-credits</code> matters: without it, your credits hide the spending and the alert stays quiet until they run out.",
         box("Budget alert", '''gcloud billing budgets create \\
  --billing-account="$BILLING_ACCOUNT" \\
  --display-name="pellworth-alert" \\
  --budget-amount=8 \\
  --calendar-period=month \\
  --filter-projects="projects/$PROJECT_ID" \\
  --credit-types-treatment=exclude-all-credits \\
  --threshold-rule=percent=0.5 \\
  --threshold-rule=percent=0.9 \\
  --threshold-rule=percent=1.0,basis=forecasted-spend''')),
    step("<strong>Set the spend cap, by hand.</strong> The command line has no option for this one. Open <a href=\"https://console.cloud.google.com/billing/budgets\">Budgets and alerts</a>, choose your personal billing account, and click <strong>Create new budget</strong>. Then: <strong>Spend cap enforcement</strong> and the name <code>pellworth-cap</code>; one project, <strong>Pellworth Lab</strong>; one service, <strong>Cloud Run</strong>; target amount about five US dollars, in your billing currency; <strong>Finish</strong>."),
    step("<strong>Prove it.</strong> This saves a check script and runs it. The script only reads. It prints no project, account or billing IDs, so its output is safe to share. You want <code>6 of 6 ready</code>.",
         box("Check everything", install)),
])

questions = [
    (2, "1 · Your budget alert is set to 8 and you have spent 9. What has Google Cloud done?",
     ["Paused the project", "Deleted the most expensive resource", "Sent an email, and carried on charging", "Refused all new deployments"],
     "An alert is a message. It does not cap usage. Only a spend cap pauses anything, and only for the one service it watches."),
    (0, "2 · You have a Cloud Run spend cap. Which forgotten item still costs money all month?",
     ["A small Postgres database", "A Cloud Run service with no visitors", "An API that is switched on but unused", "An empty project"],
     "Databases are not on the spend cap list, and they bill for every hour they run. An idle Cloud Run service scales to zero."),
    (3, "3 · A deploy fails and says the Cloud Run API is not enabled. Which switch did you miss?",
     ["The project", "The billing link", "The region", "The API for that product, in that project"],
     "APIs are off until you ask, and they are switched on per project. A new project starts without Cloud Run, even if your last project had it."),
]
quiz_html = quiz(questions)

D = "https://docs.cloud.google.com"
sources = [
    ("Project IDs, and projects without an organisation", f"{D}/resource-manager/docs/creating-managing-projects"),
    ("Linking billing to a project", f"{D}/sdk/gcloud/reference/billing/projects/link"),
    ("Budget alerts and what they do not do", f"{D}/billing/docs/how-to/budgets"),
    ("Spend caps: four services, one project, monthly", f"{D}/billing/docs/how-to/budgets-spend-caps"),
    ("Reading a spend cap's state", f"{D}/billing/docs/how-to/budget-api-spend-cap"),
    ("Cloud Shell: authorising, and settings that do not persist", f"{D}/shell/docs/how-cloud-shell-works"),
    ("Regions and price tiers for Cloud Run", f"{D}/run/docs/locations"),
    ("Database, Kubernetes and network prices", "https://cloud.google.com/sql/pricing"),
]
cov = covered(sources, "Constructed example; the company and its story are invented")

cheat = [("Three switches", "Project, billing link, API. Check them in that order."),
         ("Alert or cap", "An alert emails you. A cap pauses one service in one project."),
         ("Cap covers", "Cloud Run, Cloud Run functions, Gemini API, Gemini agent platform."),
         ("Cap misses", "Databases, Kubernetes, virtual machines, storage, addresses."),
         ("Exclude credits", "Otherwise credits hide the spending from your alert."),
         ("Every new session", "source ~/pellworth/env.sh, then set the project again.")]
cheat_html = cheats(cheat)
DESC = "Session 1 of 6. Create a Google Cloud project, link billing, set a budget alert and a spend cap, and prove all of it with one script."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong> is a constructed example: a supplier of industrial spare parts in Southeast Asia. Its technicians ask three things all day. Which part fits? Is it in stock? When will it arrive? Over six sessions you will put a small service online that answers the second question. Tonight you build the safe place it will live in.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> Your own Google Cloud project with an alert, a spend cap and a script that says <code>6 of 6 ready</code>. Nothing you create tonight costs money while it sits idle.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers projects, billing and APIs", "Three switches before anything runs", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Google Cloud will not run a paid product until three things are true. A project exists. A billing account is linked to it. The product's API is switched on inside it.</p>
    {fig_a}
    {card("live", "What each switch really does", 4, "<p><strong>The project</strong> is the box. Every resource lives in exactly one project, and shutting the project down shuts down everything in it. That is why you get a fresh one here: cleaning up later is one command.</p><p><strong>The billing link</strong> says who pays. One billing account can pay for many projects. Unlink it and the paid products in that project stop.</p><p><strong>The API</strong> is a switch per product, per project. Switching one on costs nothing by itself. You pay when you use the product.</p>", True)}
    {card("self", "Where is the organisation?", 2, '<p>Companies put projects inside folders, inside an organisation, and permissions flow down that tree. A personal account can create projects with no organisation above them, which is what you will do tonight. The full tree is in <a href="https://phoebefu6.github.io/learn-gcp-with-phoebe/">Learn GCP with Phoebe</a>.</p>')}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers budgets and spend caps", "An alert tells you. A cap stops you.", '<span class="tag concept">5 min live</span>')}
    <p class="lede">People often set a budget and believe they are protected. A budget alert only sends email. A spend cap is a different kind of budget, and it does pause things.</p>
    {fig_b}
    {card("live", "What a spend cap covers, and what it does not", 3, "<p>A cap watches <strong>one service in one project, for one calendar month</strong>. Four services support it today: Cloud Run, Cloud Run functions, the Gemini API and the Gemini agent platform (formerly Vertex AI).</p><p>It does not cover databases, Kubernetes, virtual machines, storage or network addresses. Those keep running and keep charging.</p><p>It is also not instant. Google bills any overshoot as normal and suggests setting the amount a little below your real limit. Nothing is deleted when a cap triggers.</p>", True)}
    {card("self", "How do I switch a cap off?", 1, "<p>Open the budget and choose <strong>Lift spend cap</strong>. Google says services can take up to an hour to recover. Otherwise the cap lifts by itself at the start of the next month.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers idle cost", "What did you leave running?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Most surprise bills are not from heavy use. They come from something small that nobody switched off. Tick what you left on, then drag the days.</p>
    <div class="bill" id="bill"></div>
    <div class="callout tip"><p><strong>Look at the last line.</strong> For everything here that costs money when idle, the spend cap saves you nothing. So in sessions 4 and 5, deleting the database and the cluster is part of the lab.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Your safe project, in seven steps", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Everything runs in Cloud Shell, Google's free terminal in the browser. Copy one box at a time and read what comes back before you go on.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> "Permission denied" on a new API usually means it is still switching on: wait two minutes and run the same box again. If a command offers to enable an API, answer <code>y</code>. Before you share any other output, remove your email, project ID and billing ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 2", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Come back cold.</strong> Close Cloud Shell, open it again, and get back to <code>6 of 6 ready</code>. You will need <code>source ~/pellworth/env.sh</code>, then the two <code>gcloud config set</code> lines from steps 2 and 4.</li>
      <li><strong>Find your alert.</strong> In Budgets and alerts, open <code>pellworth-alert</code> and find where it says credits are left out.</li>
      <li><strong>Say it in one sentence.</strong> Explain to a colleague why a spend cap would not save them from a forgotten database.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 1 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with section 1 of the Associate Cloud Engineer exam guide: setting up projects, billing, budgets and APIs. Billing exports, organisation policies and quotas are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 1 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The project is safe, so now you use it. In session 2 you put Pellworth's Part Finder online with one command, send 10% of visitors to a new version, and roll back when it misbehaves.</p>
  </div>

'''

write_page(1, "01-a-project-you-can-afford-to-break.html", "A project you can afford to break", DESC,
           'A project you can <span class="accent">afford</span> to break',
           'Before you deploy anything, build a place where a mistake costs a few dollars and not a few hundred. You will create a project, link billing, set an alert and a spend cap, then prove all of it with one script.',
           '''      <span class="chip level">🟢 Foundations</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs a personal Google account with billing</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Switches, alerts and caps</span>
      <span class="a3" style="flex:5">18-40 · Build-along: your safe project</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "bill-live.js", body)
