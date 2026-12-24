"""Build session 4 so the page and labs/04-private-data can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

LAB = Path("labs/04-private-data")


def save(target, name):
    code = (LAB / name).read_text().rstrip("\n")
    return f"cat > {target} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


a = '<g filter="url(#g4aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
a += '<rect x="250" y="62" width="250" height="150" rx="14" stroke="#137333"/><rect x="600" y="62" width="230" height="150" rx="14" stroke="#6B4A00"/>'
a += rect(20, 112, 150, 64) + rect(285, 112, 180, 64, "#E6F4EA") + rect(630, 112, 170, 64, "#FEF7E0")
a += '<path d="M172 144 L279 144" marker-end="url(#g4aAr)"/><path d="M467 144 L624 144" marker-end="url(#g4aAr)"/>'
a += '<path d="M95 178 L95 258 L715 258 L715 232" stroke-dasharray="4 9"/></g>'
a += txt("g4aH", 20, 36, "THE DATABASE HAS NO FRONT DOOR ON THE INTERNET")
a += txt("g4aH", 95, 140, "Technician app", True) + txt("g4aS", 95, 160, "on the internet", True)
a += txt("g4aH", 375, 140, "Part Finder", True) + txt("g4aS", 375, 160, "borrows 10.10.0.x", True)
a += txt("g4aH", 715, 140, "Postgres", True) + txt("g4aS", 715, 160, "lives at 10.20.x.x", True)
a += txt("g4aG", 375, 90, "Your network", True) + txt("g4aG", 715, 90, "Google's network", True) + txt("g4aG", 550, 132, "peering", True)
a += txt("g4aS", 405, 280, "No path here: a private address means nothing on the internet.", True)
fig_a = fig("g4a", 850, 300, "The technician app calls Part Finder over the internet. Part Finder borrows an address in your own network, which is joined by peering to a Google network where Postgres lives at a private address. There is no path from the internet straight to Postgres.", a, "the only way to the data is through the service")

b = '<g filter="url(#g4bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
for ox in (20, 450):
    b += rect(ox, 80, 120, 60, "#E6F4EA") + rect(ox + 260, 80, 120, 60, "#FEF7E0")
b += '<path d="M142 110 L205 110" stroke-dasharray="4 8"/>'
b += '<path d="M572 98 L704 98" marker-end="url(#g4bAr)"/><path d="M706 124 L576 124" marker-end="url(#g4bAr)"/></g>'
b += txt("g4bH", 20, 36, "SILENCE") + txt("g4bH", 450, 36, "A CLEAR NO")
for ox in (20, 450):
    b += txt("g4bH", ox + 60, 115, "Part Finder", True) + txt("g4bH", ox + 320, 115, "Postgres", True)
b += txt("g4bG", 172, 92, "hello?", True) + txt("g4bG", 638, 88, "hello, let me in", True) + txt("g4bG", 638, 146, "wrong password", True)
b += txt("g4bS", 20, 184, "You wait, then give up. Look at the network:") + txt("g4bS", 20, 202, "address, connection, firewall.")
b += txt("g4bS", 450, 184, "The answer is instant. Look at identity:") + txt("g4bS", 450, 202, "user, password, permission.")
fig_b = fig("g4b", 850, 226, "Two kinds of failure. Silence: Part Finder calls Postgres and nothing comes back, so look at the network. A clear no: Postgres answers at once that the password is wrong, so look at identity.", b, "how it fails tells you where to look")

ASK = 'bash ~/pellworth/ask.sh "$CANDIDATE" PW-100'
CAND = '''CANDIDATE=$(gcloud run services describe partfinder --format=json | python3 -c '
import json, sys
traffic = json.load(sys.stdin)["status"]["traffic"]
print(next(t["url"] for t in traffic if t.get("tag") == "candidate"))')'''


def until(word):
    return f'''for i in $(seq 30); do
  A=$({ASK}); echo "$A"
  case "$A" in *"{word}"*) break;; esac; sleep 10
done'''


steps = "".join([
    step("<strong>Get back to your service.</strong> Open <a href=\"https://shell.cloud.google.com\">Cloud Shell</a> with your personal account. You want <code>6 of 6 ready</code> from session 3.",
         box("Come back", '''source ~/pellworth/env.sh
gcloud config set project "$PROJECT_ID"
gcloud config set run/region "$REGION"
cd ~/pellworth/partfinder
URL=$(gcloud run services describe partfinder --format='value(status.url)')
python3 ~/pellworth/check3.py''')),
    step("<strong>Build a small private network.</strong> You choose two ranges of addresses. Part Finder borrows from the first. Google places the database in the second. The last command joins your network to Google's, and can take a few minutes.",
         box("Network and ranges", '''gcloud services enable compute.googleapis.com servicenetworking.googleapis.com \\
  sqladmin.googleapis.com secretmanager.googleapis.com
gcloud compute networks create pellworth-net --subnet-mode=custom
gcloud compute networks subnets create pellworth-run \\
  --network=pellworth-net --region="$REGION" --range=10.10.0.0/26
gcloud compute addresses create pellworth-db-range --global --purpose=VPC_PEERING \\
  --addresses=10.20.0.0 --prefix-length=16 --network=pellworth-net
gcloud services vpc-peerings connect --service=servicenetworking.googleapis.com \\
  --ranges=pellworth-db-range --network=pellworth-net''')),
    step("<strong>Start the database. The meter starts too.</strong> <code>--no-assign-ip</code> means no public address. <code>--async</code> hands you back the terminal while Google builds. Go and read parts 1 to 3 now.",
         box("Create Postgres", '''gcloud sql instances create pellworth-db \\
  --database-version=POSTGRES_17 --edition=enterprise --tier=db-f1-micro \\
  --region="$REGION" --storage-size=10 --no-backup \\
  --network=pellworth-net --no-assign-ip --async''')),
    step("<strong>Make a password nobody sees.</strong> It is random, goes straight into Secret Manager, and never appears on your screen or in your code. Only Part Finder's identity may read it.",
         box("Store the password", '''openssl rand -hex 24 | tr -d '\\n' | gcloud secrets create partfinder-db-password \\
  --replication-policy=automatic --data-file=-
gcloud secrets add-iam-policy-binding partfinder-db-password \\
  --member="serviceAccount:$RUN_SA" --role=roles/secretmanager.secretAccessor --format=none''')),
    step("<strong>Fill the database without opening it.</strong> Your terminal cannot reach a private address either. So you put a file in the bucket and ask Google to import it. The file also creates <code>stock_reader</code>, a role that may read one table. Create the user with that role: without it, a new user gets far wider rights.",
         box("Wait until it is ready", '''for i in $(seq 60); do
  S=$(gcloud sql instances describe pellworth-db --format='value(state)'); echo "$S"
  [ "$S" = RUNNABLE ] && break; sleep 20
done'''),
         box("Import the stock", save("~/pellworth/stock.sql", "stock.sql") + '''
gcloud storage cp ~/pellworth/stock.sql "gs://$BUCKET/stock.sql"
DB_SA=$(gcloud sql instances describe pellworth-db --format='value(serviceAccountEmailAddress)')
gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" \\
  --member="serviceAccount:$DB_SA" --role=roles/storage.objectViewer --format=none
gcloud sql databases create pellworth --instance=pellworth-db
for i in $(seq 15); do
  gcloud sql import sql pellworth-db "gs://$BUCKET/stock.sql" \\
    --database=pellworth --user=postgres --quiet && break
  echo "not yet"; sleep 20
done'''),
         box("Create a read-only user", '''gcloud sql users create partfinder --instance=pellworth-db --database-roles=stock_reader \\
  --password="$(gcloud secrets versions access 1 --secret=partfinder-db-password)"''')),
    step("<strong>Deploy version 5, to nobody.</strong> The app now asks the database. <code>--network</code> and <code>--subnet</code> let it borrow an address in your network. <code>--update-secrets</code> hands it the password at start. <code>--concurrency</code> keeps a small database from getting too many connections. Then ask it, as the technician app. The first answers may fail for a minute while the connection starts.",
         box("Version 5 of the app", save("main.py", "main_v5.py") + "\n" + save("Dockerfile", "Dockerfile") + "\n" + save("~/pellworth/ask.sh", "ask.sh")),
         box("Deploy quietly", '''DB_HOST=$(gcloud sql instances describe pellworth-db --format='value(ipAddresses[0].ipAddress)')
gcloud run deploy partfinder --source . \\
  --network=pellworth-net --subnet=pellworth-run --vpc-egress=private-ranges-only \\
  --update-env-vars="DB_HOST=$DB_HOST" \\
  --update-secrets=DB_PASSWORD=partfinder-db-password:1 --concurrency=10 \\
  --no-traffic --tag=candidate --revision-suffix=v5'''),
         box("Ask it", CAND + "\n" + until("in_stock"))),
    step("<strong>Break the network on purpose.</strong> Add a firewall rule that blocks Postgres traffic leaving your network. Watch how it fails: about five seconds of silence, then <code>cannot reach the database</code>. The password is still right. Then repair it.",
         box("Block it", '''gcloud compute firewall-rules create block-postgres --network=pellworth-net \\
  --direction=EGRESS --action=DENY --rules=tcp:5432 --destination-ranges=0.0.0.0/0
''' + until("cannot reach")),
         box("Repair it", "gcloud compute firewall-rules delete block-postgres --quiet\n" + until("in_stock"))),
    step("<strong>Release, and prove it.</strong> The script only reads, and prints no project IDs, addresses or passwords. You want <code>6 of 6 ready</code>. Copy this result before you go on.",
         box("Release and check", "gcloud run services update-traffic partfinder --to-latest --remove-tags=candidate\n" + save("~/pellworth/check4.py", "check.py") + "\npython3 ~/pellworth/check4.py")),
    step("<strong>Delete the database. Do not skip this.</strong> First move visitors back to version 4, which reads the file. It never went away. Then delete. Answer <code>y</code> to delete the database, and <code>n</code> if you are asked about a final backup: the data is invented, and <code>stock.sql</code> can rebuild it. You want <code>3 of 3 ready</code>.",
         box("Back to version 4", "gcloud run services update-traffic partfinder --to-revisions=partfinder-v4=100\n" + 'bash ~/pellworth/ask.sh "$URL" PW-100'),
         box("Delete the database", "gcloud sql instances delete pellworth-db"),
         box("Prove it is gone", "python3 ~/pellworth/check4.py gone")),
])

quiz_html = quiz([
    (0, "1 · Your service waits five seconds, then gives up on the database. Where do you look first?",
     ["The network: address, connection, firewall", "The password", "The user's permissions on the table", "The code that formats the answer"],
     "Silence means nothing answered. A wrong password or a missing permission gets an instant, clear refusal."),
    (3, "2 · The database has no public address. What does that protect you from?",
     ["A bug in Part Finder", "A teammate with too many permissions", "A forgotten bill", "Strangers on the internet trying to connect to it"],
     "It removes one way in, and it is a big one. The service can still be misused, which is why its database user can only read one table."),
    (2, "3 · You finish the lab and close your laptop. Your spend cap is still armed. Is that enough?",
     ["Yes, the cap covers the whole project", "Yes, an idle database is free", "No, a database bills until you delete it, and the cap does not cover it", "No, the cap only works during office hours"],
     "Your cap watches Cloud Run. A database bills for every hour it runs. Stopping it helps, but storage is still charged."),
])
D = "https://docs.cloud.google.com"
cov = covered([
    ("Joining your network to Google's for a private database", f"{D}/sql/docs/postgres/configure-private-services-access"),
    ("Creating Postgres with no public address", f"{D}/sql/docs/postgres/configure-private-ip"),
    ("Letting Cloud Run into your network, and subnet size", f"{D}/run/docs/configuring/vpc-direct-vpc"),
    ("Giving a service a password safely", f"{D}/run/docs/configuring/services/secrets"),
    ("Importing a SQL file from a bucket", f"{D}/sql/docs/postgres/import-export/import-export-sql"),
    ("What a new database user may do", f"{D}/sql/docs/postgres/create-manage-users"),
    ("Blocking traffic with firewall rules", f"{D}/sdk/gcloud/reference/compute/firewall-rules/create"),
    ("Calling a test address with the right token", f"{D}/run/docs/authenticating/service-to-service"),
    ("Database prices, stopping and deleting", "https://cloud.google.com/sql/pricing"),
], "Constructed example; the stock table and the office network are invented")
cheat_html = cheats([
    ("Silence", "Network: address, connection, firewall."),
    ("Instant no", "Identity: user, password, permission."),
    ("Join the network", "--network=NET --subnet=SUBNET --vpc-egress=private-ranges-only"),
    ("Give a password", "--update-secrets=NAME=SECRET:1"),
    ("Read-only user", "Create the role in SQL first, then add --database-roles=ROLE"),
    ("End the bill", "gcloud sql instances delete NAME"),
])

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we are")}
    <p class="lede">Part Finder reads its stock from a file. That worked for four parts. <strong>Pellworth Parts</strong>, our constructed example, keeps its real stock in a Postgres database, and will not put that database on the internet. Your job is to give Part Finder a private way in.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with.</strong> A service that reaches a database strangers cannot see, one failure you caused and fixed, and proof that nothing is left on the bill.</p></div>
    <div class="callout tip"><p><strong>Start the slow part now.</strong> Google needs several minutes to build a database, sometimes more than ten. Do <a href="#demo-1">steps 1 to 3</a> first, then read parts 1 to 3 while it works.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers private networks", "A database with no front door", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Some addresses only mean something inside a private network. Every address starting with <code>10.</code> is one of them. Give the database one of those and nothing else, and the internet has nowhere to knock.</p>
    {fig_a}
    {card("live", "Four words you will meet", 3, "<p><strong>Network</strong>: your own private space in Google Cloud. <strong>Subnet</strong>: a range of addresses inside it, in one region. <strong>Peering</strong>: a join between two networks, so private addresses work across both. <strong>Firewall rule</strong>: a statement about which traffic may enter or leave.</p><p>The database does not sit in your network. Google runs it in a network of its own, and peering connects the two.</p>", True)}
    {card("self", "Is there another way to do this?", 1, "<p>Yes. Google also offers Private Service Connect, and now recommends it over the method used here, because it allows connections from more than one network. This lab uses peering: it needs fewer parts, and you will meet it in many existing projects.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers finding faults", "How it fails tells you where to look", '<span class="tag concept">5 min live</span>')}
    <p class="lede">When a service cannot use its database, people often start changing passwords. Look at the kind of failure first. It halves the search.</p>
    {fig_b}
    {card("live", "Two locks on the same data", 2, "<p>The private network decides who can knock. The database user decides what they may do once inside. You need both.</p><p>A new database user in Cloud SQL gets wide rights unless you say otherwise. So you create a role that can read one table, and give the user that role. If someone takes over Part Finder, they can read stock levels, and they cannot change them.</p>", True)}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers address ranges", "Pick addresses that will not clash", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You choose the ranges once, and changing them later is painful. Two rules cover most of it: big enough, and no overlap with a network you may need to join.</p>
    <div class="bill" id="plan"></div>
    <div class="callout tip"><p><strong>Reading a range.</strong> The number after the slash works backwards: a smaller number is a bigger range. <code>/26</code> holds 64 addresses, and <code>/25</code> holds 128.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "A private way in, then the bill back to zero", '<span class="tag demo">★ 22 min + waiting time · everyone builds</span>')}
    <p class="lede">Keep one Cloud Shell tab open, and copy one box at a time. Leave time to finish step 9 in the same sitting.</p>
    <div class="callout win"><p><strong>What this costs.</strong> The database bills from the moment it exists: about 1.3 US cents an hour with its storage, at the default prices on Google's page. Your region may cost more. For one sitting that is a few cents. Forgotten for a month it is about $9, more than your $8 alert. Your spend cap will not stop it.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If Cloud Shell disconnects.</strong> Run the first box again. If a command says something already exists, that step already worked: go to the next box. If you are in step 7, first run the first four lines of the box called "Ask it" to set <code>CANDIDATE</code>.</p></div>
    <div class="callout tip"><p><strong>If you must stop halfway.</strong> Run step 9 anyway. You can create the database again next time.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 5", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Check the bill.</strong> Tomorrow, open Billing reports and find the line for Cloud SQL. Did it stop growing?</li>
      <li><strong>Sort the failures.</strong> For each of these, say silence or a clear no: wrong password, missing firewall permission, table the user may not read, wrong private address.</li>
      <li><strong>Ask it at work.</strong> Pick one database your team uses. Does it have a public address? Who would know?</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 4 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with the networking and database parts of the Associate Cloud Engineer exam: networks, subnets, firewall rules, private addresses and Cloud SQL. Load balancers, VPNs and shared networks are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 4 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Part Finder is a container, and a container can live in more than one place. In session 5 you run the same one on Kubernetes, compare the work and the cost, and delete the cluster before it bills you.</p>
  </div>

'''
write_page(4, "04-reach-the-private-data.html", "Reach the private data",
           "Session 4 of 6. Connect a Cloud Run service to a Postgres database with no public address, break the network on purpose, and delete everything that bills.",
           'Reach the <span class="accent">private</span> data',
           "Pellworth's stock lives in a database that must never be on the internet. Build a private way in, keep the password out of sight, then bring the bill back to zero.",
           '''      <span class="chip level">🟠 Challenging</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs your service from session 3</span>
      <span class="chip time">45 min + waiting time</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Networks, faults, addresses</span>
      <span class="a3" style="flex:5">18-40 · Build-along: private data, then delete</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "net-live.js", body)
