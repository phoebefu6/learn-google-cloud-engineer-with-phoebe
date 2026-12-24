/* The forgotten bill. List prices per hour in USD, read 24 December 2026 on Google's pricing pages. */
(function () {
  var ITEMS = [
    { id: "sql", name: "Smallest Postgres database (before storage)", hourly: 0.0105, on: true, cap: false },
    { id: "app", name: "One small app on Kubernetes (half a CPU, 2 GiB)", hourly: 0.5 * 0.0445 + 2 * 0.0049225, on: true, cap: false },
    { id: "ip", name: "One reserved address nobody uses", hourly: 0.01, on: true, cap: false },
    { id: "gke", name: "A second Kubernetes cluster (management fee only)", hourly: 0.10, on: false, cap: false },
    { id: "run", name: "Cloud Run service with no visitors", hourly: 0, on: true, cap: true }
  ];
  var CREDIT = 10;
  function compute(ids, days) {
    var hourly = 0, capped = 0;
    ITEMS.forEach(function (i) {
      if (ids.indexOf(i.id) < 0) return;
      hourly += i.hourly;
      if (i.cap) capped += i.hourly;
    });
    var total = hourly * 24 * days;
    return { total: total, stoppable: capped * 24 * days, creditDays: hourly ? CREDIT / (hourly * 24) : Infinity };
  }
  if (typeof module !== "undefined") { module.exports = compute; return; }
  var root = document.getElementById("bill");
  if (!root) return;
  function usd(n) { return "$" + n.toFixed(2); }
  root.innerHTML = "<h4>What did you leave running?</h4>" + ITEMS.map(function (i) {
    return '<label class="bill-row"><input type="checkbox" value="' + i.id + '"' + (i.on ? " checked" : "") + "><span>" + i.name + "</span><b>" + usd(i.hourly * 24) + " a day</b></label>";
  }).join("") + '<label class="bill-days" for="bill-range">Forgotten for <span id="bill-n"></span></label><input id="bill-range" type="range" min="1" max="90" value="30"><div class="bill-out" aria-live="polite"></div><p class="bill-foot">Computed from list prices read 24 December 2026, before tax and free allowances. The small app assumes the free monthly allowance pays its cluster fee. Prices vary by region.</p>';
  var range = root.querySelector("#bill-range");
  function draw() {
    var ids = [].map.call(root.querySelectorAll("input:checked"), function (c) { return c.value; });
    var days = +range.value, r = compute(ids, days);
    root.querySelector("#bill-n").textContent = days + (days === 1 ? " day" : " days");
    root.querySelector(".bill-out").innerHTML = "<strong>" + usd(r.total) + "</strong><br>" +
      (r.creditDays === Infinity ? "Nothing here costs money while it sits idle." : "A $10 credit covers this for " + (r.creditDays < 1 ? "less than a day" : "about " + Math.floor(r.creditDays) + (Math.floor(r.creditDays) === 1 ? " day" : " days")) + ".") +
      "<br>A spend cap would have stopped <b>" + usd(r.stoppable) + "</b> of it.";
  }
  root.addEventListener("input", draw);
  draw();
})();
