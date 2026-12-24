"""Build session 2 so the page and labs/02-ship can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

LAB = Path("labs/02-ship")


def save(target, name):
    code = (LAB / name).read_text().rstrip("\n")
    return f"cat > {target} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


a = '<g filter="url(#g2aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
xs = [20, 230, 440, 650]
for i, x in enumerate(xs):
    a += rect(x, 70, 170, 92, "#FEF7E0" if i == 3 else "#E6F4EA")
    if i < 3:
        a += f'<path d="M{x+172} 116 L{x+206} 116" marker-end="url(#g2aAr)"/>'
a += '<path d="M735 164 L735 200" marker-end="url(#g2aAr)"/>' + rect(650, 204, 170, 48) + '</g>'
a += txt("g2aH", 20, 36, "ONE COMMAND, FOUR JOBS")
for x, t1, l1, l2 in [(105, "1 · Your folder", "main.py and a", "Dockerfile"), (315, "2 · Cloud Build", "builds the", "container"),
                      (525, "3 · Artifact Registry", "stores it,", "every version"), (735, "4 · Cloud Run", "starts it as a new", "revision")]:
    a += txt("g2aH", x, 100, t1, True) + txt("g2aS", x, 124, l1, True) + txt("g2aS", x, 142, l2, True)
a += txt("g2aH", 735, 233, "A public web address", True)
a += txt("g2aS", 20, 214, "Build fails: look at job 2. Nothing went live.")
a += txt("g2aS", 20, 236, "Build works but the service will not start: look at job 4.")
fig_a = fig("g2a", 840, 276, "One deploy command does four jobs. It uploads your folder, Cloud Build builds the container, Artifact Registry stores it, and Cloud Run starts it as a new revision with a public web address.", a, "when a deploy fails, first ask which of the four jobs failed")

b = '<g filter="url(#g2bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
for ox in (20, 450):
    b += rect(ox, 118, 100, 56) + rect(ox + 230, 66, 150, 56, "#E6F4EA") + rect(ox + 230, 172, 150, 56, "#FEF7E0")
b += '<path d="M122 140 L244 98" stroke="#137333" stroke-width="7"/><path d="M122 154 L244 198" stroke="#6B4A00" stroke-width="2"/>'
b += '<path d="M552 140 L674 98" stroke="#137333" stroke-width="8"/><path d="M552 154 L674 198" stroke="#6B4A00" stroke-width="2" stroke-dasharray="3 9"/></g>'
b += txt("g2bH", 20, 36, "TRY IT ON A FEW") + txt("g2bH", 450, 36, "ROLL BACK")
for ox, p1, p2 in ((20, "90%", "10%"), (450, "100%", "0%")):
    b += txt("g2bH", ox + 50, 151, "Address", True) + txt("g2bH", ox + 305, 99, "Version 1", True) + txt("g2bH", ox + 305, 205, "Version 2", True)
    b += txt("g2bG", ox + 146, 100, p1) + txt("g2bG", ox + 146, 204, p2)
b += txt("g2bS", 20, 262, "The address stays the same. Only the split changes.")
b += txt("g2bS", 450, 262, "Version 1 was never removed, so nothing is rebuilt.")
fig_b = fig("g2b", 850, 284, "Two pictures of the same address. While trying a release, 90 percent of visitors go to version 1 and 10 percent to version 2. After a rollback, 100 percent go to version 1 and none to version 2.", b, "a rollback moves visitors, not code")

VISIT = 'python3 ~/pellworth/traffic.py "$URL"'
steps = "".join([
    step("<strong>Get back to your safe project.</strong> Open <a href=\"https://shell.cloud.google.com\">Cloud Shell</a> with your personal account. You want <code>6 of 6 ready</code> before you go on.",
         box("Come back", '''source ~/pellworth/env.sh
gcloud config set project "$PROJECT_ID"
gcloud config set run/region "$REGION"
bash ~/pellworth/check.sh''')),
    step("<strong>Write the service.</strong> The first box is all of Part Finder: one Python file, and a Dockerfile that says how to run it. The second box saves two helpers. One edits the app later, the other pretends to be 200 visitors.",
         box("The app", "mkdir -p ~/pellworth/partfinder && cd ~/pellworth/partfinder\n" + save("main.py", "main_v1.py") + "\n" + save("Dockerfile", "Dockerfile")),
         box("Two helpers", save("~/pellworth/to_v2.py", "to_v2.py") + "\n" + save("~/pellworth/traffic.py", "traffic.py"))),
    step("<strong>Ship version 1.</strong> The first time, you are asked to create a place to store containers: answer <code>y</code>. A build usually takes a minute or two. Then ask your live service about a part.",
         box("Deploy", '''gcloud run deploy partfinder --source . \\
  --allow-unauthenticated --max-instances=2 --revision-suffix=v1'''),
         box("Ask it something", '''URL=$(gcloud run services describe partfinder --format='value(status.url)')
curl -s "$URL/PW-100"; echo''')),
    step("<strong>Ship version 2 to nobody.</strong> Version 2 also says when the part arrives. <code>--no-traffic</code> puts it online with no visitors, and <code style='white-space:nowrap'>--tag</code> gives it its own address for testing. That address is public too.",
         box("Deploy quietly", '''python3 ~/pellworth/to_v2.py
gcloud run deploy partfinder --source . \\
  --no-traffic --tag=candidate --revision-suffix=v2'''),
         box("Test it on its own address", '''CANDIDATE=$(gcloud run services describe partfinder --format=json | python3 -c '
import json, sys
traffic = json.load(sys.stdin)["status"]["traffic"]
print(next(t["url"] for t in traffic if t.get("tag") == "candidate"))')
curl -s "$CANDIDATE/PW-100"; echo''')),
    step("<strong>Give it 10% of visitors.</strong> The test looked perfect. Now send real variety at it. Expect roughly 20 of the 200 visitors on version 2. Look at its <code>failed</code> column.",
         box("Move 10%", "gcloud run services update-traffic partfinder --to-tags=candidate=10"),
         box("Send 200 visitors", VISIT)),
    step("<strong>Take it back.</strong> Do not debug while visitors are failing. Move everyone to version 1 first, then count again. If version 2 still shows up, wait a few seconds and repeat.",
         box("Roll back", "gcloud run services update-traffic partfinder --to-revisions=partfinder-v1=100"),
         box("Count again", VISIT)),
    step("<strong>Find it and fix it.</strong> Ask version 2 for <code>PW-300</code>, the part that is out of stock. It has no arrival date, and the code assumed every part has one. The fix returns an empty date. Deploy version 3 and count.",
         box("See the failure", 'curl -s "$CANDIDATE/PW-300"; echo'),
         box("Fix and deploy", '''sed -i 's/days\\[part\\]/days.get(part)/' main.py
gcloud run deploy partfinder --source . --revision-suffix=v3'''),
         box("Who gets version 3?", VISIT)),
    step("<strong>Notice what did not happen.</strong> The deploy succeeded, yet every visitor still gets version 1. Your rollback pinned them there, and new deploys respect the pin. Release it. This also removes the test address, so the broken version is no longer reachable.",
         box("Send everyone to the latest", "gcloud run services update-traffic partfinder --to-latest --remove-tags=candidate"),
         box("Count one last time", VISIT)),
    step("<strong>Prove it.</strong> The script only reads, and prints no project IDs or addresses. You want <code>5 of 5 ready</code>.",
         box("Check everything", save("~/pellworth/check2.sh", "check.sh") + "\nbash ~/pellworth/check2.sh")),
])

quiz_html = quiz([
    (1, "1 · Version 2 is failing for some visitors. What do you do first?",
     ["Read the code until you find the bug", "Move all visitors back to the version that worked", "Delete the service and deploy again", "Raise the maximum number of copies"],
     "Stop the damage first. The old version is still there, so moving visitors back needs no build. Then debug at your own pace."),
    (3, "2 · You rolled back, fixed the bug and deployed. The deploy succeeded, but visitors still see the old version. Why?",
     ["The build failed silently", "Cloud Run needs an hour to update", "The browser saved the old page", "Traffic is still pinned to the old version"],
     "Once you choose a split, later deploys keep it. Send traffic to the latest version when you are ready."),
    (0, "3 · Version 2 passed your test on its own address, then failed for visitors. What did the test miss?",
     ["A kind of request you did not try", "The container was different", "The test address runs older code", "Cloud Run changes code under load"],
     "It was the same code in the same container. The test asked about a part in stock. Visitors also asked about one that was not."),
])
D = "https://docs.cloud.google.com"
cov = covered([
    ("Deploying from a folder, and what gets built", f"{D}/run/docs/deploying-source-code"),
    ("Deploy options: no traffic, tags, revision names, maximum copies", f"{D}/sdk/gcloud/reference/run/deploy"),
    ("Rollbacks, gradual releases, and why later deploys keep a split", f"{D}/run/docs/rollouts-rollbacks-traffic-migration"),
    ("Moving traffic, and how the rest is shared out", f"{D}/sdk/gcloud/reference/run/services/update-traffic"),
    ("What a container must do: port, address, revision name", f"{D}/run/docs/container-contract"),
    ("Public access", f"{D}/run/docs/authenticating/public"),
    ("Cloud Run prices and idle copies", "https://cloud.google.com/run/pricing"),
], "Constructed example; the parts, stock levels and bug are invented")
cheat_html = cheats([
    ("Ship", "gcloud run deploy NAME --source ."),
    ("Ship to nobody", "Add --no-traffic --tag=candidate, then test the tagged address."),
    ("Try 10%", "gcloud run services update-traffic NAME --to-tags=candidate=10"),
    ("Roll back", "gcloud run services update-traffic NAME --to-revisions=OLD=100"),
    ("Release the pin", "gcloud run services update-traffic NAME --to-latest"),
    ("When it breaks", "Move visitors first. Debug second."),
])

grant = box("Only if the build is denied", """NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
gcloud projects add-iam-policy-binding "$PROJECT_ID" --role=roles/run.builder \\
  --member="serviceAccount:$NUMBER-compute@developer.gserviceaccount.com" """.rstrip())

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we are")}
    <p class="lede">Session 1 gave you a project with an alert and a spend cap. Now <strong>Pellworth Parts</strong>, our constructed example, gets its first service. Part Finder answers one question for a technician: is this part in stock? You will put it online, improve it, find out the improvement is broken, and undo it.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with.</strong> A live service on its third version, one rollback you did yourself, and a script that says <code>5 of 5 ready</code>.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers deploying", "One command, four jobs", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You run one command in a folder of code and get back a web address. In between, four things happen, and each can fail in its own way.</p>
    {fig_a}
    {card("live", "What is a revision?", 3, "<p>Every deploy creates a <strong>revision</strong>: a frozen copy of your container and its settings. Revisions are never edited. A change makes a new one, and the old one stays.</p><p>That is what makes a rollback easy. A revision with no visitors shrinks to zero copies, and copies that are not running are not charged.</p>", True)}
    {card("self", "What does the container have to do?", 2, "<p>Listen on address <code>0.0.0.0</code>, on the port Cloud Run gives it in the <code>PORT</code> setting, normally 8080. A service that listens on <code>127.0.0.1</code> works on your laptop and fails on Cloud Run.</p><p>Cloud Run also sets <code>K_REVISION</code>. Part Finder returns it in every answer, so you can see which version served each visitor.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers traffic", "A rollback moves visitors, not code", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Deploying puts code online. Traffic decides who meets it. Keep those two apart and a bad release becomes a small event.</p>
    {fig_b}
    {card("live", "The pin that surprises people", 2, "<p>Normally each new deploy takes all the visitors. That stops once you deploy with <code>--no-traffic</code> or choose a split yourself. From then on, later deploys keep your split and the new version gets nobody.</p><p>The deploy still says it succeeded. You will meet this in step 7.</p>", True)}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers release size", "How small should the first release be?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A tiny release hurts fewer people. It also takes longer to show you a problem. Move the sliders and watch both numbers.</p>
    <div class="bill" id="canary"></div>
    <div class="callout tip"><p><strong>Try this.</strong> Send 1% of visitors to a version that fails for one in 50. After 200 visitors you have almost certainly seen nothing, and that does not mean it works.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Ship it, break it, take it back", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Keep one Cloud Shell tab open for the whole lab. Copy one box at a time, and wait for each deploy to finish.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If the build says permission denied.</strong> Some new projects do not let the builder do its job. Run the box below, wait two minutes, and deploy again.</p></div>
    {grant}
    <div class="callout tip"><p><strong>If Cloud Shell disconnects.</strong> Run the first box again, then <code>cd ~/pellworth/partfinder</code> and the lines that set <code>URL</code> and, after step 4, <code>CANDIDATE</code>. If a deploy says the revision name already exists, that deploy already worked: go to the next box.</p></div>
    <div class="callout win"><p><strong>What this costs.</strong> A few hundred short visits come to well under one US cent of Cloud Run time at list price. Three small builds and one small container should fit inside the free monthly allowances. The service is public, so leave the limit of 2 copies in place.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 3", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Test better.</strong> Write down the four requests that would have caught the bug before any visitor did. One should be a part that does not exist.</li>
      <li><strong>See it in the console.</strong> Open Cloud Run, choose <code>partfinder</code>, and find the page that lists your three revisions and their traffic.</li>
      <li><strong>Look at who can call it.</strong> Open your service address in a private browser window. Ask yourself who should really be able to see Pellworth's stock.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 2 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with the Cloud Run parts of the Associate Cloud Engineer exam: deploying a service, releasing new versions and splitting traffic. Deploying from a repository and triggering services from events are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 2 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Part Finder is online and anyone can call it. In session 3 you give the service its own identity, take away the permissions it does not need, and close the door to strangers.</p>
  </div>

'''
write_page(2, "02-ship-it-then-take-it-back.html", "Ship it, then take it back",
           "Session 2 of 6. Put a small service online with one command, send 10% of visitors to a new version, and roll back when it fails.",
           'Ship it, then take it <span class="accent">back</span>',
           "Put a small service online with one command. Send a few visitors to a new version, watch it fail, and undo it without rebuilding anything.",
           '''      <span class="chip level">🟢 Foundations</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs your project from session 1</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Deploys, traffic, release size</span>
      <span class="a3" style="flex:5">18-40 · Build-along: ship, break, roll back</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "canary-live.js", body)
