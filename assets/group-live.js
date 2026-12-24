/* Group the failures: 48 generated log lines per case, counted live. The lines are invented, the counting is real. */
(function () {
  var PARTS = ["PW-100", "PW-200", "PW-300", "PW-400"], VERSIONS = ["version 8", "version 9"], CALLERS = ["phone app", "website"];
  var CASES = [
    { name: "Case 1", rule: function () { return true; }, truth: "Everyone fails, whichever way you group. Look at what all visits share: a permission, a network, a file." },
    { name: "Case 2", rule: function (l) { return l.part === "PW-300"; }, truth: "Grouping by part splits it cleanly: PW-300 always fails and the rest never do. Look at that part's data." },
    { name: "Case 3", rule: function (l) { return l.version === "version 9"; }, truth: "Grouping by version splits it cleanly: version 9 always fails. Send visitors back to version 8, then look at what changed." }
  ];
  function lines(c) {
    var out = [], seed = 11 + c * 7;
    function pick(a) { seed = (seed * 1103515245 + 12345) % 2147483648; return a[Math.floor(seed / 2147483648 * a.length)]; }
    for (var i = 0; i < 48; i++) {
      var l = { part: PARTS[i % 4], version: pick(VERSIONS), caller: pick(CALLERS) };
      l.failed = CASES[c].rule(l); out.push(l);
    }
    return out;
  }
  function count(c, by) {
    var g = {};
    lines(c).forEach(function (l) { var k = l[by]; g[k] = g[k] || { failed: 0, all: 0 }; g[k].all++; if (l.failed) g[k].failed++; });
    return g;
  }
  if (typeof module !== "undefined") { module.exports = count; return; }
  var root = document.getElementById("group");
  if (!root) return;
  function radios(name, items) {
    return items.map(function (x, i) { return '<label class="bill-row"><input type="radio" name="' + name + '" value="' + x[0] + '"' + (i ? "" : " checked") + "><span>" + x[1] + "</span></label>"; }).join("");
  }
  root.innerHTML = "<h4>What do the failures have in common?</h4>" +
    '<p class="bill-days">Pick a case</p>' + radios("g-c", CASES.map(function (c, i) { return [i, c.name]; })) +
    '<p class="bill-days">Count failures by</p>' + radios("g-b", [["caller", "Who asked"], ["part", "Which part"], ["version", "Which version answered"]]) +
    '<div class="bill-out" aria-live="polite"></div><details class="card"><summary>Check your answer<span class="caret">▶</span></summary><div class="body"><p class="g-t"></p></div></details>' +
    '<p class="bill-foot">Counted live from 48 invented log lines per case.</p>';
  function val(n) { return root.querySelector('input[name="' + n + '"]:checked').value; }
  function draw() {
    var c = +val("g-c"), g = count(c, val("g-b"));
    root.querySelector(".bill-out").innerHTML = Object.keys(g).sort().map(function (k) { return "<b>" + k + "</b>: " + g[k].failed + " of " + g[k].all + " failed"; }).join("<br>");
    root.querySelector(".g-t").textContent = CASES[c].truth;
  }
  root.addEventListener("change", function (e) { if (e.target.name === "g-c") root.querySelector("details").open = false; draw(); });
  draw();
})();
