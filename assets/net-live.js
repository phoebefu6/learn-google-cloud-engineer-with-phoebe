/* Address planner: real range arithmetic. Two copies' worth of addresses per running copy, reserved in blocks of 16, /26 or larger: Google's direct VPC egress docs, read 24 December 2026. */
(function () {
  var TAKEN = [
    { name: "the database range", start: "10.20.0.0", bits: 16 },
    { name: "Pellworth's office network", start: "192.168.0.0", bits: 16 }
  ];
  function num(ip) { return ip.split(".").reduce(function (n, p) { return n * 256 + +p; }, 0); }
  function compute(start, bits, copies) {
    var size = Math.pow(2, 32 - bits), from = num(start), to = from + size - 1;
    return {
      size: size,
      need: Math.ceil(copies * 2 / 16) * 16,
      clash: TAKEN.filter(function (t) { var a = num(t.start); return from <= a + Math.pow(2, 32 - t.bits) - 1 && a <= to; }).map(function (t) { return t.name; }),
      allowed: bits <= 26
    };
  }
  if (typeof module !== "undefined") { module.exports = compute; return; }
  var root = document.getElementById("plan");
  if (!root) return;
  var STARTS = ["10.10.0.0", "10.20.8.0", "192.168.4.0"];
  root.innerHTML = "<h4>Pick addresses for Part Finder</h4>" + STARTS.map(function (s, i) {
    return '<label class="bill-row"><input type="radio" name="plan" value="' + s + '"' + (i ? "" : " checked") + "><span>Start at " + s + "</span></label>";
  }).join("") +
    '<label class="bill-days" for="plan-size">Size of the range: <span id="plan-size-v"></span></label><input id="plan-size" type="range" min="4" max="10" value="6">' +
    '<label class="bill-days" for="plan-copies">Copies running at once: <span id="plan-copies-v"></span></label><input id="plan-copies" type="range" min="1" max="200" value="2">' +
    '<div class="bill-out" aria-live="polite"></div><p class="bill-foot">Computed from the ranges. Assumes two addresses per running copy, reserved in blocks of 16, and Google\'s minimum size of /26. The office network is invented.</p>';
  function draw() {
    var bits = 32 - +root.querySelector("#plan-size").value, copies = +root.querySelector("#plan-copies").value;
    var start = root.querySelector("input:checked").value, r = compute(start, bits, copies), notes = [];
    root.querySelector("#plan-size-v").textContent = "/" + bits + ", " + r.size + " addresses";
    root.querySelector("#plan-copies-v").textContent = copies;
    if (r.clash.length) notes.push("It overlaps with " + r.clash.join(" and ") + ". Traffic could not tell the two apart.");
    if (!r.allowed) notes.push("Cloud Run needs /26 or larger.");
    if (r.need > r.size) notes.push(copies + " copies need about " + r.need + " addresses.");
    root.querySelector(".bill-out").innerHTML = "<strong>" + (notes.length ? "Pick again" : "This works") + "</strong><br>" +
      (notes.length ? notes.join("<br>") : "About " + r.need + " of " + r.size + " addresses used, and no overlap.");
  }
  root.addEventListener("input", draw);
  draw();
})();
