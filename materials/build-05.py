"""Build session 5 so the page and labs/05-two-homes can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, quiz, rect, step, txt, write_page

LAB = Path("labs/05-two-homes")


def save(target, name):
    code = (LAB / name).read_text().rstrip("\n")
    return f"cat > {target} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


a = '<g filter="url(#g5aSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
COLS = [(20, "Virtual machine", ["Your container", "Restarts and copies", "The machine"], 3),
        (300, "Kubernetes (Autopilot)", ["Your container", "Restarts and copies", "The machine"], 2),
        (580, "Cloud Run", ["Your container", "Restarts and copies", "The machine"], 1)]
for x, _, rows, yours in COLS:
    for i in range(3):
        a += rect(x, 76 + i * 58, 240, 46, "#FEF7E0" if i < yours else "#E6F4EA")
a += '</g>' + txt("g5aH", 20, 30, "WHO LOOKS AFTER WHAT")
for x, name, rows, yours in COLS:
    a += txt("g5aH", x + 120, 62, name, True)
    for i, r in enumerate(rows):
        a += txt("g5aH", x + 120, 96 + i * 58, r, True) + txt("g5aS", x + 120, 113 + i * 58, "you" if i < yours else "Google", True)
a += txt("g5aS", 20, 278, "More control on the left.") + f'<text class="g5aS" x="820" y="278" text-anchor="end">Less work on the right.</text>'
fig_a = fig("g5a", 850, 298, "Who looks after what. On a virtual machine you look after the container, the restarts and copies, and the machine. On Kubernetes Autopilot you look after the container and describe the copies, and Google looks after the machine. On Cloud Run you look after only the container.", a, "yellow is your job, green is Google's")

b = '<g filter="url(#g5bSk)" stroke="#14261A" stroke-width="2" fill="none" stroke-linecap="round">'
b += rect(20, 74, 200, 84, "#FEF7E0") + rect(320, 74, 210, 84, "#E6F4EA") + rect(630, 74, 200, 84)
b += '<path d="M222 116 L314 116" marker-end="url(#g5bAr)"/><path d="M532 98 L624 98" marker-end="url(#g5bAr)"/><path d="M628 136 L536 136" marker-end="url(#g5bAr)"/></g>'
b += txt("g5bH", 20, 36, "YOU STATE A WISH. KUBERNETES KEEPS CHECKING IT.")
for x, t1, l1, l2 in [(120, "Your file", "2 copies of", "this container"), (425, "Kubernetes", "compares the wish", "with what is running"), (730, "Your copies", "called pods", "one just died")]:
    b += txt("g5bH", x, 102, t1, True) + txt("g5bS", x, 124, l1, True) + txt("g5bS", x, 142, l2, True)
b += txt("g5bG", 268, 106, "apply", True) + txt("g5bG", 578, 88, "start one", True) + txt("g5bG", 578, 156, "only 1 left", True)
b += txt("g5bS", 20, 198, "You never say \"start a copy\". You say how many there should be, and the difference gets fixed.")
fig_b = fig("g5b", 850, 220, "You write a file that says two copies of this container. Kubernetes compares the wish with what is running. When a copy dies and only one is left, Kubernetes starts another.", b, "you will delete a copy in the lab and watch this happen")

WHERE = '--location="$REGION"'
MEMBER = '''NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
POD="principal://iam.googleapis.com/projects/$NUMBER/locations/global/workloadIdentityPools/$PROJECT_ID.svc.id.goog/subject/ns/default/sa/partfinder"'''

steps = "".join([
    step("<strong>Get back to your service.</strong> Open <a href=\"https://shell.cloud.google.com\">Cloud Shell</a> with your personal account. You want <code>3 of 3 ready</code>: Part Finder on version 4, and no database.",
         box("Come back", '''source ~/pellworth/env.sh
gcloud config set project "$PROJECT_ID"
gcloud config set run/region "$REGION"
python3 ~/pellworth/check4.py gone''')),
    step("<strong>Start the cluster. The meter starts too.</strong> The first box gives the cluster's machines an identity with two small jobs: report on themselves, and download your container. The second box asks for a cluster where Google manages the machines. It is slow, so go and read parts 1 to 3.",
         box("An identity for the machines", '''gcloud services enable container.googleapis.com
gcloud iam service-accounts create pellworth-nodes --display-name="Cluster machines"
NODES=pellworth-nodes@$PROJECT_ID.iam.gserviceaccount.com
for i in $(seq 12); do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$NODES" \\
    --role=roles/container.defaultNodeServiceAccount --condition=None --format=none && break
  echo "not yet"; sleep 10
done
gcloud artifacts repositories add-iam-policy-binding cloud-run-source-deploy --location="$REGION" \\
  --member="serviceAccount:$NODES" --role=roles/artifactregistry.reader --format=none'''),
         box("Create the cluster", f'''gcloud container clusters create-auto pellworth-gke {WHERE} \\
  --network=pellworth-net --create-subnetwork=name=pellworth-gke,range=10.30.0.0/20 \\
  --service-account="pellworth-nodes@$PROJECT_ID.iam.gserviceaccount.com" --async''')),
    step("<strong>Point at the same container.</strong> No new build. This finds the exact container behind version 4 and writes a file that asks Kubernetes for two copies of it. Read the file: <code>replicas</code>, <code>image</code> and <code>requests</code> are the lines that matter. You should see <code>Found it</code>.",
         box("Find it and write the file", '''IMAGE=$(gcloud run revisions describe partfinder-v4 --format='value(status.imageDigest)')
case "$IMAGE" in *docker.pkg.dev*@sha256:*) echo "Found it";; *) echo "Not found. Run step 1 again, then this box";; esac
cat > ~/pellworth/partfinder.yaml <<END_OF_FILE
''' + (LAB / "partfinder.yaml").read_text().rstrip("\n") + "\nEND_OF_FILE\n" + save("~/pellworth/askgke.sh", "askgke.sh"))),
    step("<strong>Hand over the file.</strong> When the cluster says <code>RUNNING</code>, connect to it and apply the file. The first start can take several minutes, because Google has to add a machine for you.",
         box("Wait for the cluster", f'''for i in $(seq 60); do
  S=$(gcloud container clusters describe pellworth-gke {WHERE} --format='value(status)'); echo "$S"
  [ "$S" = RUNNING ] && break; sleep 20
done'''),
         box("Apply", f'''gcloud container clusters get-credentials pellworth-gke {WHERE}
kubectl apply -f ~/pellworth/partfinder.yaml
kubectl rollout status deployment/partfinder --timeout=15m''')),
    step("<strong>Same container, no permission.</strong> The first box should answer <code>cannot read the stock file (403)</code>. You have seen this before. The container moved, and its identity did not move with it. Here it runs as a Kubernetes identity that nobody has met. Grant that identity the same single permission.",
         box("Ask it", "bash ~/pellworth/askgke.sh PW-100"),
         box("One role, one bucket, again", MEMBER + '''
gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" \\
  --member="$POD" --role=roles/storage.objectViewer --format=none
for i in $(seq 40); do
  A=$(bash ~/pellworth/askgke.sh PW-100); echo "$A"
  case "$A" in *in_stock*) break;; esac; sleep 10
done''')),
    step("<strong>Kill a copy, then check everything.</strong> Delete one pod and list them again. A new one is already there, with a new name and a young <code>AGE</code>. Nobody told Kubernetes to start it. Then run the check. You want <code>6 of 6 ready</code>. Copy this result before you go on.",
         box("Kill one", '''kubectl get pods
kubectl delete "$(kubectl get pods -l app=partfinder -o name | head -1)"
kubectl get pods
kubectl rollout status deployment/partfinder --timeout=10m'''),
         box("Check both homes", save("~/pellworth/check5.py", "check.py") + "\npython3 ~/pellworth/check5.py")),
    step("<strong>Delete the cluster. Do not skip this.</strong> Answer <code>y</code> when asked. It can take several minutes. Then take back the pods' permission, and prove both are gone. You want <code>3 of 3 ready</code>.",
         box("Delete the cluster", f"gcloud container clusters delete pellworth-gke {WHERE}"),
         box("Take back the permission, and prove it", MEMBER + '''
gcloud storage buckets remove-iam-policy-binding "gs://$BUCKET" \\
  --member="$POD" --role=roles/storage.objectViewer --format=none
python3 ~/pellworth/check5.py gone''')),
])

quiz_html = quiz([
    (1, "1 · The container works on Cloud Run and gets a 403 on Kubernetes. What changed?",
     ["The code", "The identity it runs as", "The stock file", "The container"],
     "It is the same container, byte for byte. Permissions belong to an identity, and the new home gave it a different one."),
    (2, "2 · You asked for two copies and one dies at night. What happens on Kubernetes?",
     ["You get an email and restart it", "Visitors get errors until morning", "Kubernetes sees one copy where there should be two, and starts another", "The cluster is deleted"],
     "You stated how many there should be. Kubernetes keeps comparing that with what is running, and fixes the difference."),
    (0, "3 · An internal tool gets 300 visits a day, all in office hours. Which home do you try first?",
     ["Cloud Run", "Kubernetes with two copies", "A virtual machine", "Two clusters, to be safe"],
     "At that size Cloud Run fits inside the free monthly allowance and costs nothing between visits. Copies kept running on Kubernetes are paid for all night."),
])
D = "https://docs.cloud.google.com"
cov = covered([
    ("Creating a cluster where Google manages the machines", f"{D}/kubernetes-engine/docs/how-to/creating-an-autopilot-cluster"),
    ("Giving pods an identity, with no keys", f"{D}/kubernetes-engine/docs/how-to/workload-identity"),
    ("What a pod asks for, and the limits", f"{D}/kubernetes-engine/docs/concepts/autopilot-resource-requests"),
    ("Cloud Run and Kubernetes files compared", f"{D}/run/docs/migrate/from-kubernetes"),
    ("What deleting a cluster removes, and what it leaves", f"{D}/kubernetes-engine/docs/how-to/deleting-a-cluster"),
    ("Kubernetes prices and the free cluster credit", "https://cloud.google.com/kubernetes-engine/pricing"),
    ("Cloud Run prices and the free allowance", "https://cloud.google.com/run/pricing"),
], "Constructed example; the visit numbers are invented")
cheat_html = cheats([
    ("Start with", "Cloud Run, unless you can name what it cannot do for you."),
    ("Create", "gcloud container clusters create-auto NAME"),
    ("Hand over a wish", "kubectl apply -f FILE"),
    ("See what runs", "kubectl get pods"),
    ("New home, new identity", "Grant the permission again, to the new identity."),
    ("End the bill", "gcloud container clusters delete NAME"),
])

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we are")}
    <p class="lede">Someone at <strong>Pellworth Parts</strong>, our constructed example, asks a fair question: "Other companies use Kubernetes. Should we?" You could argue about it. Or you could run the same Part Finder in both places for one hour, and answer with what you saw.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with.</strong> One container running in two homes, a reason to choose one of them, and proof that the cluster is gone.</p></div>
    <div class="callout tip"><p><strong>Start the slow part now.</strong> A cluster needs several minutes to build. Do <a href="#demo-1">steps 1 and 2</a> first, then read parts 1 to 3 while it works.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers choosing a home", "Three homes for one container", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A container is a sealed box: your code and everything it needs. Any of these three homes can run it. What changes is how much of the work is yours.</p>
    {fig_a}
    {card("live", "When is each one the right answer?", 3, "<p><strong>Cloud Run</strong>: a service that answers requests, with traffic that comes and goes. Start here.</p><p><strong>Kubernetes</strong>: many services that depend on each other, a team that already runs it, or software you bought that is only delivered as a Kubernetes package.</p><p><strong>A virtual machine</strong>: old software that expects a whole computer, or a need to control the operating system. You also get to patch it.</p>", True)}
    {card("self", "What is Autopilot?", 1, "<p>Google offers two kinds of cluster. In Autopilot, Google picks and manages the machines, and in this setup you pay for what your copies ask for. In Standard, you choose the machines and pay for them, busy or not. This lab uses Autopilot.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers Kubernetes", "You state a wish, and it keeps checking", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Kubernetes has a lot of vocabulary and one main idea. You write down how things should be. It compares that with how things are, again and again, and fixes the difference.</p>
    {fig_b}
    {card("live", "Four words you will meet", 2, "<p><strong>Cluster</strong>: the whole Kubernetes system. <strong>Pod</strong>: one running copy of your container. <strong>Deployment</strong>: your wish, such as two copies of this container. <strong>kubectl</strong>: the command that hands over wishes and asks what is running.</p>", True)}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers cost", "Pay per visit, or pay to be ready", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Cloud Run charges while it answers. Kubernetes charges for the copies you keep, busy or idle. So the cheaper home depends on your traffic.</p>
    <div class="bill" id="homes"></div>
    <div class="callout tip"><p><strong>Find the crossing point.</strong> Leave everything else alone and move the visits. Then ask how many services you know that get that much traffic. Your team's time is not on this chart, and it often costs more than either line.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "One container, two homes", '<span class="tag demo">★ 22 min + waiting time · everyone builds</span>')}
    <p class="lede">Keep one Cloud Shell tab open, and copy one box at a time. Leave time to finish step 7 in the same sitting.</p>
    <div class="callout win"><p><strong>What this costs.</strong> A cluster costs 10 US cents an hour. Google gives each billing account a monthly credit that covers one like this, so your first should be free. The two copies cost about 3 cents an hour together, at default prices. For one sitting that is a few cents. Forgotten for a month it is about $20, or about $90 if the credit is already used. Your spend cap will not stop it.</p></div>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If Cloud Shell disconnects.</strong> Run the first box again. From step 4 on, also run the <code>get-credentials</code> line. If a command says something already exists, that step already worked: go to the next box.</p></div>
    <div class="callout tip"><p><strong>If the copies do not start.</strong> Run <code>kubectl get pods</code>. <code>Pending</code> means Google is still adding a machine, so wait. <code>ImagePullBackOff</code> means the machines cannot download your container: run the last command of the box "An identity for the machines" again, then wait two minutes.</p></div>
    <div class="callout tip"><p><strong>If you must stop halfway.</strong> Run step 7 anyway.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 6", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Answer Pellworth.</strong> Write three sentences: which home you recommend, why, and what would change your mind.</li>
      <li><strong>Count the steps.</strong> Compare this lab with session 2. How many commands did each home need before the first answer?</li>
      <li><strong>Check the bill.</strong> Tomorrow, open Billing reports and look for Kubernetes Engine. Is there a credit beside the charge?</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 5 gets stamped in your passport.</p>
    {quiz_html}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{cov}</div>
    <p>Helps with the compute parts of the Associate Cloud Engineer exam: choosing between Cloud Run, Kubernetes and virtual machines, and deploying to a cluster. Creating virtual machines, Standard clusters and node pools are not covered here.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 5 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheat_html}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>You have built it, protected it and moved it. In the last session something is wrong with Part Finder and nobody tells you what. You find it from the logs, fix it, and then take the whole project down.</p>
  </div>

'''
write_page(5, "05-same-container-different-home.html", "Same container, different home",
           "Session 5 of 6. Run the same container on Cloud Run and on Kubernetes, compare the work and the cost, then delete the cluster.",
           'Same container, <span class="accent">different</span> home',
           "Should this run on Kubernetes? Put the same container in both places, see what each one asks of you and what it costs, then delete the cluster.",
           '''      <span class="chip level">🟠 Challenging</span>
      <span class="chip audience">Data and AI people new to running Google Cloud</span>
      <span class="chip audience">Needs your service from session 4</span>
      <span class="chip time">45 min + waiting time</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Homes, Kubernetes, cost</span>
      <span class="a3" style="flex:5">18-40 · Build-along: one container, two homes</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "homes-live.js", body)
