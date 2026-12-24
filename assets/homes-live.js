/* Cloud Run or Kubernetes: monthly cost from list prices read on Google's pricing pages, 24 December 2026 (default column, USD). */
(function () {
  function compute(visits, ms, copies, secondCluster) {
    var sec = visits * Math.ceil(ms / 100) / 10;
    var run = Math.max(0, sec - 180000) * 0.000024 + Math.max(0, sec * 0.5 - 360000) * 0.0000025 + Math.max(0, visits - 2e6) * 0.4 / 1e6;
    var pods = copies * 720 * (0.25 * 0.0445 + 0.5 * 0.0049225) + (secondCluster ? 72 : 0);
    return { run: run, pods: pods };
  }
  if (typeof module !== "undefined") { module.exports = compute; return; }
  var root = document.getElementById("homes");
  if (!root) return;
  var STEPS = [0, 1e4, 1e5, 5e5, 1e6, 2e6, 3e6, 5e6, 1e7, 2e7, 5e7];
  root.innerHTML = "<h4>Which home is cheaper this month?</h4>" +
    '<label class="bill-days" for="hm-v">Visits in the month: <span id="hm-v-v"></span></label><input id="hm-v" type="range" min="0" max="10" value="2">' +
    '<label class="bill-days" for="hm-ms">Time to answer one visit: <span id="hm-ms-v"></span></label><input id="hm-ms" type="range" min="1" max="20" value="2">' +
    '<label class="bill-days" for="hm-c">Copies kept running on Kubernetes: <span id="hm-c-v"></span></label><input id="hm-c" type="range" min="1" max="10" value="2">' +
    '<label class="bill-row"><input type="checkbox" id="hm-2"><span>This is my second cluster, so the free credit is already used</span></label>' +
    '<div class="bill-out" aria-live="polite"></div><p class="bill-foot">Computed from Google\'s default list prices, read 24 December 2026, for 30 days. Cloud Run: 1 CPU and 512 MiB, one visit at a time, after the free monthly allowance. Kubernetes: a quarter CPU and 512 MiB per copy, and it assumes your copies can keep up. Network traffic is left out, and your region may cost more.</p>';
  function el(id) { return root.querySelector("#" + id); }
  function usd(n) { return "$" + n.toFixed(2); }
  function draw() {
    var visits = STEPS[+el("hm-v").value], ms = +el("hm-ms").value * 100, copies = +el("hm-c").value;
    var r = compute(visits, ms, copies, el("hm-2").checked);
    el("hm-v-v").textContent = visits.toLocaleString("en-US");
    el("hm-ms-v").textContent = ms + " milliseconds";
    el("hm-c-v").textContent = copies;
    root.querySelector(".bill-out").innerHTML = "<strong>" + (r.run <= r.pods ? "Cloud Run" : "Kubernetes") + "</strong> costs less<br>Cloud Run: <b>" + usd(r.run) + "</b><br>Kubernetes: <b>" + usd(r.pods) + "</b>";
  }
  root.addEventListener("input", draw);
  draw();
})();
