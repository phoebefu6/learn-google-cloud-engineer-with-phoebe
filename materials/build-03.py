"""Build session 3 so the page and labs/03-identity can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

LAB = Path("labs/03-identity")


def save(target, name):
    code = (LAB / name).read_text().rstrip("\n")
    return f"cat > {target} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


a = '<g filter="url(#g3aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
a += rect(20, 96, 170, 80) + rect(340, 96, 170, 80, "#E6F4EA") + rect(660, 96, 170, 80, "#FEF7E0")
a += '<path d="M192 136 L334 136" marker-end="url(#g3aAr)"/><path d="M512 136 L654 136" marker-end="url(#g3aAr)"/></g>'
a += txt("g3aH", 20, 36, "ONE SERVICE, TWO SEPARATE QUESTIONS")
for x, t1, l1 in [(105, "The caller", "a person or an app"), (425, "Part Finder", "runs as its own identity"), (745, "Stock file", "in a private bucket")]:
    a += txt("g3aH", x, 130, t1, True) + txt("g3aS", x, 152, l1, True)
a += txt("g3aG", 263, 118, "Who may call it?", True) + txt("g3aG", 583, 118, "What may it reach?", True)
a += txt("g3aS", 263, 206, "Invoker role,", True) + txt("g3aS", 263, 224, "granted on the service", True)
a += txt("g3aS", 583, 206, "Viewer role,", True) + txt("g3aS", 583, 224, "granted on the bucket", True)
fig_a = fig("g3a", 850, 250, "A caller reaches Part Finder, and Part Finder reaches a stock file. Who may call it is decided by the Invoker role granted on the service. What it may reach is decided by the Viewer role granted on the bucket.", a, "answering one question never answers the other")

b = '<g filter="url(#g3bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
b += rect(20, 60, 130, 56, "#FEF7E0")
for y in (60, 136, 212):
    b += rect(250, y, 140, 50)
b += '<path d="M152 88 L244 86" marker-end="url(#g3bAr)"/><path d="M152 96 L244 156" marker-end="url(#g3bAr)"/><path d="M146 116 L244 230" marker-end="url(#g3bAr)"/>'
b += rect(480, 136, 130, 56, "#E6F4EA") + rect(700, 136, 130, 56)
b += '<path d="M612 152 L694 152" marker-end="url(#g3bAr)"/><path d="M698 176 L616 176" marker-end="url(#g3bAr)"/></g>'
b += txt("g3bH", 20, 36, "A KEY FILE GETS COPIED") + txt("g3bH", 480, 36, "AN IDENTITY ASKS EACH TIME")
b += txt("g3bH", 85, 93, "Key file", True) + txt("g3bS", 320, 90, "a laptop", True) + txt("g3bS", 320, 166, "a code repository", True) + txt("g3bS", 320, 242, "a chat message", True)
b += txt("g3bH", 545, 169, "Part Finder", True) + txt("g3bH", 765, 169, "Google", True)
b += txt("g3bG", 655, 138, "who am I?", True) + txt("g3bG", 655, 202, "short token", True)
b += txt("g3bS", 20, 292, "Works from anywhere until someone deletes it.") + txt("g3bS", 480, 292, "Nothing to copy, and each token soon expires.")
fig_b = fig("g3b", 850, 314, "Two ways to prove who a service is. A key file is copied to a laptop, a code repository and a chat message, and works until deleted. A service with an attached identity asks Google for a short-lived token each time, so there is nothing to copy.", b, "the safest key is the one that was never made")

TRY = '''TOKEN=$(gcloud auth print-access-token --impersonate-service-account="$RUN_SA" 2>/dev/null)
echo "Read:   $(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $TOKEN" \\
  "https://storage.googleapis.com/storage/v1/b/$BUCKET/o/stock.json?alt=media")"
echo "Change: $(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" -d '{}' \\
  "https://storage.googleapis.com/upload/storage/v1/b/$BUCKET/o?uploadType=media&name=stock.json")"'''

steps = "".join([
    step("<strong>Get back to your service.</strong> Open <a href=\"https://shell.cloud.google.com\">Cloud Shell</a> with your personal account. You want <code>5 of 5 ready</code> from session 2.",
         box("Come back", '''source ~/pellworth/env.sh
gcloud config set project "$PROJECT_ID"
gcloud config set run/region "$REGION"
cd ~/pellworth/partfinder
URL=$(gcloud run services describe partfinder --format='value(status.url)')
bash ~/pellworth/check2.sh''')),
    step("<strong>Ask who it is today.</strong> You never chose an identity, so Google used a default one, shared by everything that does not choose. The second box lists what that identity may do. On a personal project you will probably see <code>roles/editor</code>: permission to change almost everything.",
         box("Who are you?", "gcloud run services describe partfinder --format='value(spec.template.spec.serviceAccountName)'"),
         box("What may you do?", '''NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
gcloud projects get-iam-policy "$PROJECT_ID" --flatten='bindings[].members' \\
  --filter="bindings.members:$NUMBER-compute@developer.gserviceaccount.com" \\
  --format='value(bindings.role)' ''')),
    step("<strong>Create two identities.</strong> One is for Part Finder. The other stands in for the app that technicians use. Neither gets a role yet, and neither gets a key. The second box lets <em>you</em> act as them for testing. Being the project owner is not enough for that. If it says an account does not exist, wait a minute and run that box again.",
         box("Two identities", '''cat >> ~/pellworth/env.sh <<'EOF'
export BUCKET=$PROJECT_ID-stock
export RUN_SA=partfinder-run@$PROJECT_ID.iam.gserviceaccount.com
export APP_SA=partfinder-app@$PROJECT_ID.iam.gserviceaccount.com
EOF
source ~/pellworth/env.sh
gcloud services enable iam.googleapis.com iamcredentials.googleapis.com storage.googleapis.com
gcloud iam service-accounts create partfinder-run --display-name="Part Finder service"
gcloud iam service-accounts create partfinder-app --display-name="Technician app"'''),
         box("Let me test as them", '''ME=$(gcloud config get-value account 2>/dev/null)
for SA in "$RUN_SA" "$APP_SA"; do
  gcloud iam service-accounts add-iam-policy-binding "$SA" \\
    --member="user:$ME" --role=roles/iam.serviceAccountTokenCreator --format=none
done''')),
    step("<strong>Move the stock into a private file.</strong> Until now the stock levels sat inside the code. The first box puts them in a storage bucket that can never be made public by accident. The second box is version 4 of the app. Find <code>load_stock</code>: it asks Google for a token, then reads the file. There is no password anywhere.",
         box("A private bucket", save("~/pellworth/stock.json", "stock.json") + '''
gcloud storage buckets create "gs://$BUCKET" --location="$REGION" \\
  --uniform-bucket-level-access --public-access-prevention
gcloud storage cp ~/pellworth/stock.json "gs://$BUCKET/stock.json"'''),
         box("Version 4 of the app", save("main.py", "main_v4.py"))),
    step("<strong>Deploy it as the new identity, to nobody.</strong> The same quiet release as session 2. Then test it. You should get <code>cannot read the stock file (403)</code>. That is the right answer: the identity is real and has no permission. Your visitors still see version 3.",
         box("Deploy quietly", '''gcloud run deploy partfinder --source . \\
  --service-account="$RUN_SA" --update-env-vars="BUCKET=$BUCKET" \\
  --no-traffic --tag=candidate --revision-suffix=v4'''),
         box("Test it", '''CANDIDATE=$(gcloud run services describe partfinder --format=json | python3 -c '
import json, sys
traffic = json.load(sys.stdin)["status"]["traffic"]
print(next(t["url"] for t in traffic if t.get("tag") == "candidate"))')
curl -s "$CANDIDATE/PW-100"; echo''')),
    step("<strong>Grant one permission, in one place.</strong> Read files, in this bucket only. Permission changes usually take about two minutes, so the second box keeps asking until it works. Then send everyone to version 4.",
         box("One role, one bucket", '''gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" \\
  --member="serviceAccount:$RUN_SA" --role=roles/storage.objectViewer --format=none'''),
         box("Wait for it", '''for i in $(seq 40); do
  curl -sf "$CANDIDATE/PW-100" && echo && break
  echo "not yet"; sleep 10
done'''),
         box("Release", "gcloud run services update-traffic partfinder --to-latest --remove-tags=candidate")),
    step("<strong>Become the service, and try to misbehave.</strong> This borrows Part Finder's identity for two requests: read the file, then replace it. You want <code>200</code> for the first and <code>403</code> for the second. A <code>401</code> means your own permission to test has not arrived yet, so wait a minute and repeat.",
         box("Read, then change", TRY)),
    step("<strong>Close the front door.</strong> Anyone on the internet can still call Part Finder. Remove that, and let in only the technician app. The second box waits until strangers get <code>403</code>, then until the app gets an answer.",
         box("Out with everyone, in with one", '''gcloud run services remove-iam-policy-binding partfinder \\
  --member=allUsers --role=roles/run.invoker --format=none
gcloud run services add-iam-policy-binding partfinder \\
  --member="serviceAccount:$APP_SA" --role=roles/run.invoker --format=none'''),
         box("Stranger, then app", '''for i in $(seq 40); do
  CODE=$(curl -s -o /dev/null -w '%{http_code}' "$URL/PW-100")
  echo "stranger: $CODE"; [ "$CODE" = 403 ] && break; sleep 10
done
ID_TOKEN=$(gcloud auth print-identity-token --impersonate-service-account="$APP_SA" \\
  --audiences="$URL" --include-email 2>/dev/null)
for i in $(seq 40); do
  curl -sf -H "Authorization: Bearer $ID_TOKEN" "$URL/PW-100" && echo && break
  echo "app: not yet"; sleep 10
done''')),
    step("<strong>Prove it.</strong> The script only reads, and prints no project IDs, addresses or tokens. You want <code>6 of 6 ready</code>.",
         box("Check everything", save("~/pellworth/check3.py", "check.py") + "\npython3 ~/pellworth/check3.py")),
])

quiz_html = quiz([
    (2, "1 · Your service gets a 403 when it reads a file. What is the smallest fix?",
     ["Make the bucket public", "Give its identity the Editor role on the project", "Give its identity a read role on that bucket", "Create a key file and put it in the container"],
     "One role, on one resource, for one identity. The other three also make the error go away, and each opens far more than this service needs."),
    (1, "2 · You closed the service to strangers. Which question did that answer?",
     ["What the service may reach", "Who may call the service", "Which version visitors get", "Whether the bucket is private"],
     "Calling the service and what the service can reach are separate. A private service with the Editor role can still do a lot of damage if its code is taken over."),
    (3, "3 · A teammate wants a key file so their script can act as the service. What do you offer?",
     ["The key, sent in a private message", "The key, kept in the code repository", "Your own password", "Permission to borrow the identity, with their own sign-in"],
     "Borrowing an identity is called impersonation. It uses short-lived tokens, and you can take it away from one person. By default a key file never expires."),
])
D = "https://docs.cloud.google.com"
cov = covered([
    ("Which identity a service runs as, and how it gets tokens", f"{D}/run/docs/securing/service-identity"),
    ("Default identities and the Editor role", f"{D}/iam/docs/service-account-types"),
    ("Letting callers in, and keeping others out", f"{D}/run/docs/securing/managing-access"),
    ("Calling a private service from another identity", f"{D}/run/docs/authenticating/service-to-service"),
    ("Borrowing an identity for testing", f"{D}/docs/authentication/use-service-account-impersonation"),
    ("Why to avoid key files", f"{D}/iam/docs/best-practices-for-managing-service-account-keys"),
    ("What the storage viewer role allows", f"{D}/storage/docs/access-control/iam-roles"),
    ("How long permission changes take", f"{D}/iam/docs/access-change-propagation"),
], "Constructed example; the stock levels and the technician app are invented")
cheat_html = cheats([
    ("Two questions", "Who may call it? What may it reach? Answer both."),
    ("Own identity", "gcloud run deploy NAME --service-account=EMAIL"),
    ("Smallest grant", "One role, on one resource. Not on the project."),
    ("403 or 401", "403: no permission, or no sign-in at all. 401: a token was sent but not accepted."),
    ("Test as a service", "Add --impersonate-service-account=EMAIL"),
    ("After a change", "Wait about two minutes before you decide it failed."),
])

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we are")}
    <p class="lede">Part Finder works, and it has two problems. Anyone on the internet can call it. And if someone took it over, they might control far more than a stock list. <strong>Pellworth Parts</strong>, our constructed example, would not accept either. Today you fix both.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with.</strong> A private service that can read exactly one bucket, one app allowed to call it, no key files, and a script that says <code>6 of 6 ready</code>.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers identity", "One service, two separate questions", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A running service has an identity, much like a person with a staff badge. Google calls it a <strong>service account</strong>. It appears on both sides of the picture: callers have one, and so does the service.</p>
    {fig_a}
    {card("live", "The identity you did not choose", 3, "<p>If you do not name an identity, Cloud Run uses a default one. Google warns that it may have been given the <strong>Editor</strong> role on your whole project. Newer company accounts block that automatic grant. Do not assume yours does: look.</p><p>Leave the default identity itself alone in this lab. Your builds still use it.</p>", True)}
    {card("self", "Where do roles live?", 2, '<p>A role is granted to someone, <strong>on something</strong>: a project, a bucket, a service. A role on the project reaches everything inside it. The full rules, and how grants add up, are in <a href="https://phoebefu6.github.io/learn-gcp-with-phoebe/">Learn GCP with Phoebe</a>.</p>')}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers key files", "The safest key was never made", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You can download a key file for a service account. Many tutorials begin there. You will not need one today, and rarely will on Google Cloud.</p>
    {fig_b}
    {card("live", "Impersonation: borrow it, do not copy it", 2, "<p>Sometimes a person needs to act as a service, for a test. With <strong>impersonation</strong> you stay signed in as yourself, and Google gives you a short-lived token for the other identity.</p><p>You need a role for that, granted on the service account. Take the role away and new tokens stop. There is no file to hunt down.</p>", True)}
    {card("self", "What if a key already leaked?", 1, "<p>Delete the key in Google Cloud first, then clean up the file. By default these keys never expire, so removing the file from a code repository does not help: someone may already have a copy.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers least permission", "What could a thief do?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Suppose a bug lets someone run commands as Part Finder. They can do whatever its identity can do. Choose an identity and see.</p>
    <div class="bill" id="reach"></div>
    <div class="callout tip"><p><strong>Compare the second and third choices.</strong> The role is the same. Only the place it was granted changed, and the staff files are safe.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Give it a badge, then lock the door", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Keep one Cloud Shell tab open for the whole lab, and copy one box at a time. Two boxes wait for Google to catch up. That is normal.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If Cloud Shell disconnects.</strong> Run the first box again. Its session 2 check will complain once you have moved on, and you can ignore that. If you are between steps 5 and 6, also run the box called "Test it" to set <code>CANDIDATE</code>.</p></div>
    <div class="callout tip"><p><strong>From now on, two old checks fail on purpose.</strong> <code>check2.sh</code> and <code>traffic.py</code> call the service as strangers, and strangers are now refused.</p></div>
    <div class="callout win"><p><strong>What this costs.</strong> The stock file is a few hundred bytes, and identities and roles are free. Expect a fraction of a US cent for storage and requests.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 4", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Change the stock without a deploy.</strong> Edit <code>stock.json</code>, set PW-300 to 5, and copy it to the bucket again. Call the service as the app. What did you not have to do?</li>
      <li><strong>Read a refusal.</strong> In the console, open Cloud Run, choose <code>partfinder</code>, open the logs, and find a refused call from a stranger.</li>
      <li><strong>Ask it at work.</strong> Pick one service your team runs. Can anyone say which identity it uses, and what that identity may do?</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 3 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with the access and security section of the Associate Cloud Engineer exam: creating service accounts, granting the least permission, attaching an identity and impersonation. Custom roles are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 3 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>A file is fine for four parts. In session 4 Pellworth's stock moves into a Postgres database with no public address, and Part Finder has to find a private way in.</p>
  </div>

'''
write_page(3, "03-who-is-this-service.html", "Who is this service?",
           "Session 3 of 6. Give a Cloud Run service its own identity, grant it one permission in one place, and let in only the callers you choose.",
           'Who <span class="accent">is</span> this service?',
           "Your service runs as somebody. Give it an identity of its own, let it reach one file and nothing else, and close the door to strangers. No key files.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs your service from session 2</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Identity, keys, permission</span>
      <span class="a3" style="flex:5">18-40 · Build-along: own identity, closed door</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "reach-live.js", body)
