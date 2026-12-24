"""Build session 6 so the page and labs/06-it-broke can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

LAB = Path("labs/06-it-broke")


def save(target, name):
    code = (LAB / name).read_text().rstrip("\n")
    return f"cat > {target} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


a = '<g filter="url(#g6aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
FLOW = [(20, "Alert", ["something", "is wrong"]), (230, "Metrics", ["how many,", "since when"]), (440, "Logs", ["which ones,", "and why"]), (650, "Fix", ["then watch the", "failures stop"])]
for i, (x, _, _) in enumerate(FLOW):
    a += rect(x, 60, 180, 84, "#FEF7E0" if i == 3 else "#E6F4EA")
    if i < 3:
        a += f'<path d="M{x + 182} 102 L{x + 204} 102" marker-end="url(#g6aAr)"/>'
a += '</g>' + txt("g6aH", 20, 30, "EACH ONE ANSWERS A DIFFERENT QUESTION")
for x, t1, ls in FLOW:
    a += txt("g6aH", x + 90, 88, t1, True) + "".join(txt("g6aS", x + 90, 110 + i * 18, l, True) for i, l in enumerate(ls))
a += txt("g6aS", 20, 180, "An alert never tells you why. A log line can, if the app wrote one worth reading.")
fig_a = fig("g6a", 850, 200, "An alert says something is wrong. Metrics say how many and since when. Logs say which ones and why. Then you fix it and watch the failures stop.", a, "alert, metrics, logs, fix")

b = '<g filter="url(#g6bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
ROWS = [("Every visit fails", "something they all share", "permission, network, file"), ("One part fails", "something about that item", "its data"), ("One version fails", "something you released", "code or settings")]
for i in range(3):
    y = 50 + i * 66
    b += rect(20, y, 220, 48) + rect(300, y, 250, 48, "#E6F4EA") + rect(610, y, 220, 48, "#FEF7E0")
    b += f'<path d="M242 {y + 24} L294 {y + 24}" marker-end="url(#g6bAr)"/><path d="M552 {y + 24} L604 {y + 24}" marker-end="url(#g6bAr)"/>'
b += '</g>' + txt("g6bH", 130, 32, "WHO FAILS?", True) + txt("g6bH", 425, 32, "THE CAUSE IS", True) + txt("g6bH", 720, 32, "LOOK AT", True)
for i, (p, q, r) in enumerate(ROWS):
    y = 79 + i * 66
    b += txt("g6bG", 130, y, p, True) + txt("g6bS", 425, y, q, True) + txt("g6bG", 720, y, r, True)
fig_b = fig("g6b", 850, 252, "If every visit fails, the cause is something they all share, such as a permission, the network or a file. If one part fails, look at that part's data. If one version fails, look at the code or settings you released.", b, "who fails tells you where to look")

WAIT = '''for i in $(seq 40); do
  A=$(bash ~/pellworth/ask.sh "$URL" PW-100); echo "$A"
  case "$A" in *in_stock*) break;; esac; sleep 10
done'''

fix_all = card("live", "Every part, every version", 1, "<p>The reason says <code>403</code>: refused. The service lost its permission to read the stock file. Give it back, and wait for it to take effect.</p>" + box("Give it back", '''gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" \\
  --member="serviceAccount:$RUN_SA" --role=roles/storage.objectViewer --format=none
''' + WAIT))
fix_part = card("live", "One part, every version", 1, "<p>The reason is a <code>TypeError</code>: the code met data it did not expect. Compare the live file with your copy. One number has quotes around it, so it is text and cannot be compared with zero. Put the good file back.</p>" + box("Compare, then restore", '''gcloud storage cat "gs://$BUCKET/stock.json" | diff - ~/pellworth/stock.json
gcloud storage cp ~/pellworth/stock.json "gs://$BUCKET/stock.json"'''))
fix_version = card("live", "One version, any part", 2, "<p>A release you did not make is taking half the visits. Its reason says <code>404</code>: it asks for a file that is not there. Stop the harm first, by sending everyone back to version 6. Then correct the setting, because the next release copies it.</p>" + box("Send everyone back", "gcloud run services update-traffic partfinder --to-revisions=partfinder-v6=100")
                   + box("Correct the setting", '''gcloud run services describe partfinder --format='value(spec.template.spec.containers[0].env)'
gcloud run services update partfinder --update-env-vars="BUCKET=$BUCKET" --no-traffic'''))

steps = "".join([
    step("<strong>Get back to your service.</strong> Open <a href=\"https://shell.cloud.google.com\">Cloud Shell</a> with your personal account. You want <code>3 of 3 ready</code> from session 5.",
         box("Come back", '''source ~/pellworth/env.sh
gcloud config set project "$PROJECT_ID"
gcloud config set run/region "$REGION"
cd ~/pellworth/partfinder
URL=$(gcloud run services describe partfinder --format='value(status.url)')
python3 ~/pellworth/check5.py gone''')),
    step("<strong>Teach it to write useful logs.</strong> Version 6 gives the same answers. The difference is <code>log()</code>: one line of JSON per visit, with the part and the reason. The deploy also removes the settings left over from the deleted database. You want an answer from <code>partfinder-v6</code>.",
         box("Version 6 of the app", save("main.py", "main_v6.py")),
         box("Deploy, then release", '''gcloud run deploy partfinder --source . --no-traffic --revision-suffix=v6 \\
  --update-env-vars="BUCKET=$BUCKET,PROJECT_ID=$PROJECT_ID" --remove-env-vars=DB_HOST \\
  --remove-secrets=DB_PASSWORD --clear-network
gcloud run services update-traffic partfinder --to-revisions=partfinder-v6=100
''' + 'bash ~/pellworth/ask.sh "$URL" PW-100')),
    step("<strong>Ask to be told.</strong> This makes your email a place to send alerts, then sends one when Part Finder logs an error. It waits at least five minutes between emails. If Cloud Shell offers to install something, answer <code>y</code>.",
         box("Alert me", '''gcloud services enable logging.googleapis.com monitoring.googleapis.com
''' + save("~/pellworth/alert.json", "alert.json") + '''
ME=$(gcloud config get-value account 2>/dev/null)
for i in $(seq 12); do
  CHANNEL=$(gcloud beta monitoring channels create --display-name="Me" --type=email \\
    --channel-labels="email_address=$ME" --format='value(name)') && break
  echo "not yet"; sleep 10
done
gcloud monitoring policies create --policy-from-file="$HOME/pellworth/alert.json" \\
  --notification-channels="$CHANNEL" --format='value(displayName)\'''')),
    step("<strong>Break it.</strong> This saves three small tools, then plants one fault in your own service. There are three faults, and the order is random. So reading the script will not tell you which one you have.",
         box("Save the tools", "\n".join([save("~/pellworth/pw.py", "pw.py"), save("~/pellworth/break_it.py", "break_it.py"), save("~/pellworth/look.py", "look.py")])),
         box("Break something", "python3 ~/pellworth/break_it.py")),
    step("<strong>Find it.</strong> The first box counts failures by part and by version. The second shows the last few raw error lines. Decide what the failures have in common <em>before</em> you open a fix.",
         box("Count the failures", "python3 ~/pellworth/look.py"),
         box("Read the errors", '''gcloud logging read 'resource.type="cloud_run_revision" AND severity>=ERROR AND jsonPayload.why:*' \\
  --freshness=30m --limit=5 --format='table(timestamp, jsonPayload.part, jsonPayload.why)\'''')),
    step("<strong>Fix it, then break the next one.</strong> Open the one card that matches what you found. Then run <strong>Break something</strong> again. It first checks that your fix worked, then plants the next fault. Repeat until it says <code>All three faults found and fixed</code>.",
         fix_all, fix_part, fix_version, box("Break something", "python3 ~/pellworth/break_it.py")),
    step("<strong>Check everything.</strong> You want <code>6 of 6 ready</code>. Copy this result now, because the next step removes everything it looks at.",
         box("Check", save("~/pellworth/check6.py", "check.py") + "\npython3 ~/pellworth/check6.py")),
    step("<strong>Take it all down.</strong> First, open <a href=\"https://console.cloud.google.com/billing\">Billing</a>, then <strong>Budgets and alerts</strong>. Delete the budget alert and the spend cap you made in session 1. They belong to your billing account, so check their names. Then the box below disconnects billing and shuts the project down. Answer <code>Y</code> when asked. You want <code>DELETE_REQUESTED</code>.",
         box("Shut the project down", '''echo "About to shut down: $PROJECT_ID"
gcloud billing projects unlink "$PROJECT_ID" --format='value(billingEnabled)'
gcloud projects delete "$PROJECT_ID"
gcloud projects describe "$PROJECT_ID" --format='value(lifecycleState)\'''')),
])

quiz_html = quiz([
    (2, "1 · Errors start. Every part is affected, but only visits answered by the newest version fail. What do you do first?",
     ["Restore the stock file", "Give the service more permissions", "Send visitors back to the last good version", "Read the new code line by line"],
     "The failures share a version, so the cause is in the release. Going back stops the harm in seconds. Then you can look for the cause without anyone waiting."),
    (0, "2 · Which log line helps most at 3 in the morning?",
     ["failed, part PW-200, why: stock file refused: 403", "ERROR", "something broke", "answered"],
     "It says which visit failed and why. You can search and count by each of those. The others only tell you what the alert already did."),
    (1, "3 · You shut the project down by mistake. What now?",
     ["Nothing can be done", "Restore it within 30 days, and link billing again yourself", "Create a new project with the same ID", "Restart Cloud Shell"],
     "A shut-down project waits 30 days, and an owner can restore it. Billing is not linked again for you, and some stored files may be deleted sooner. A project ID can never be used twice."),
])
D = "https://docs.cloud.google.com"
cov = covered([
    ("Writing logs that Cloud Run understands", f"{D}/run/docs/logging"),
    ("The special fields in a JSON log line", f"{D}/logging/docs/structured-logging"),
    ("Searching logs", f"{D}/logging/docs/view/logging-query-language"),
    ("Alerts that start from a log line", f"{D}/logging/docs/alerting/log-based-alerts"),
    ("Metrics you get without setup", f"{D}/run/docs/monitoring"),
    ("Going back to an earlier version", f"{D}/run/docs/rollouts-rollbacks-traffic-migration"),
    ("Shutting down and restoring a project", f"{D}/resource-manager/docs/delete-restore-projects"),
], "Constructed example; the faults are planted")
cheat_html = cheats([
    ("First question", "Who fails, and what do they share?"),
    ("Read errors", "gcloud logging read 'severity&gt;=ERROR' --limit=5"),
    ("Stop the harm", "gcloud run services update-traffic NAME --to-revisions=GOOD=100"),
    ("Write logs", "One line of JSON: severity, message, which item, why."),
    ("After a rollback", "Correct the setting too. The next release copies it."),
    ("End everything", "gcloud projects delete PROJECT_ID"),
])

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we are")}
    <p class="lede">A technician at <strong>Pellworth Parts</strong>, our constructed example, calls: "Part Finder is broken." That is all you get. Today you break your own service three times, find each cause from the logs, and fix it. Then you take the whole project down.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with.</strong> A way to find a fault you were told nothing about, an alert that finds you first, and a cloud account with nothing left running.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers logs, metrics and alerts", "Know what each tool can tell you", '<span class="tag concept">5 min live</span>')}
    <p class="lede">People open the logs first and start scrolling. It is quicker to go from the wide question to the narrow one.</p>
    {fig_a}
    {card("live", "What makes a log line useful?", 2, "<p>Write one line of JSON for each visit: how serious it is, which item it was about, and why it failed. Google turns each field into something you can search and count.</p><p>Tell visitors less than you tell the logs. Version 6 answers <code>something broke</code> to the visitor, and writes the real reason to the log.</p>", True)}
    {card("self", "Where are the metrics?", 1, "<p>Open Cloud Run in the console, choose your service, then the <strong>Metrics</strong> tab. Request count and request latencies are there without any setup, and Google does not charge for them. They show when the failures began.</p>")}
    {card("self", "What is a trace?", 1, "<p>A trace is a number that follows one visit. Version 6 writes it into each log line, so Google can show the app's line together with the line Cloud Run writes for the same visit. It matters more when one visit passes through several services.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers finding faults", "Ask who fails", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You do not need to guess the cause. Count the failures in groups. When one group holds all of them, you know where to look.</p>
    {fig_b}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers narrowing down", "Try it on 48 visits", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Pick a case, then change how you count. You are looking for the view where one group fails every time and the others never do.</p>
    <div class="bill" id="group"></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Three faults, then lights out", '<span class="tag demo">★ 22 min + waiting time · everyone builds</span>')}
    <p class="lede">Keep one Cloud Shell tab open, and copy one box at a time. The waiting time is for permissions and logs to catch up.</p>
    <div class="callout win"><p><strong>What this costs.</strong> Nothing here should cost more than a few cents. There is no database and no cluster, and Google gives each project 50 GiB of logs a month free.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If Cloud Shell disconnects.</strong> Run the first box again, then go on from the step you were on. The tools remember which faults you have had.</p></div>
    <div class="callout tip"><p><strong>What "shut down" means.</strong> The project stops working at once and billing stops. For 30 days you can still restore it with <code>gcloud projects undelete</code>, though some stored files may go sooner. Charges from before the shutdown can still take a day or two to appear. Your files in <code>~/pellworth</code> stay, because Cloud Shell belongs to you and not to the project.</p></div>
    <div class="callout tip"><p><strong>Want to keep Part Finder?</strong> Stop before step 8. With no visitors it costs close to nothing, and your alert and spend cap stay on.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "After the course", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Write the incident note.</strong> For one fault, write four lines for Pellworth: what people saw, what caused it, how you fixed it, and what will stop it next time.</li>
      <li><strong>Prevent one.</strong> Which of the three faults could a check before release have caught? What would the check do?</li>
      <li><strong>Check the bill.</strong> In two days, open Billing reports. The line for this project should be flat.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 6 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with the operations parts of the Associate Cloud Engineer exam: logs, metrics, alerts and managing a running service. Exporting logs to other places and custom metrics are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 6 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">You finished</span>
    <p>You set limits on a project, released a service and took it back, gave it its own identity, connected it to private data, moved it to another home, and found three faults from the logs. Then you turned it all off. That is the full life of a small cloud service.</p>
  </div>

'''
write_page(6, "06-it-broke-find-it-fix-it.html", "It broke. Find it, fix it",
           "Session 6 of 6. Find three planted faults from the logs, fix them, set an alert, then shut the whole project down.",
           'It broke. <span class="accent">Find it</span>, fix it, tear it down',
           "Three faults, planted in random order. Find each one from the logs, fix it, then shut the project down so nothing is left running.",
           '''      <span class="chip level">🟠 Challenging</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs your service from session 5</span>
      <span class="chip time">45 min + waiting time</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Logs, alerts, who fails</span>
      <span class="a3" style="flex:5">18-40 · Build-along: three faults, then lights out</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "group-live.js", body)
