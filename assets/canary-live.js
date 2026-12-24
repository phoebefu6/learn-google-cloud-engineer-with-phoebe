/* Small release, small damage: expected failures and the chance of noticing, computed from the sliders. */
(function () {
  function compute(share, oneIn, visitors) {
    var p = share / 100 / oneIn;
    return { small: visitors * p, full: visitors / oneIn, notice: 1 - Math.pow(1 - p, visitors) };
  }
  if (typeof module !== "undefined") { module.exports = compute; return; }
  var root = document.getElementById("canary");
  if (!root) return;
  function slider(id, label, min, max, value) {
    return '<label class="bill-days" for="cn-' + id + '">' + label + ' <span id="cn-' + id + '-v"></span></label><input id="cn-' + id + '" type="range" min="' + min + '" max="' + max + '" value="' + value + '">';
  }
  root.innerHTML = "<h4>How small should the first release be?</h4>" +
    slider("share", "Visitors sent to the new version:", 1, 100, 10) +
    slider("one", "The new version fails for one visitor in", 1, 50, 4) +
    slider("vis", "Visitors before you look at the numbers:", 1, 50, 10) +
    '<div class="bill-out" aria-live="polite"></div><p class="bill-foot">Computed in your browser from the three sliders. Assumes each visitor is independent and that you spot a failure as soon as one is counted.</p>';
  function el(id) { return root.querySelector("#cn-" + id); }
  function draw() {
    var share = +el("share").value, one = +el("one").value, visitors = +el("vis").value * 20;
    var r = compute(share, one, visitors), pct = r.notice * 100;
    el("share-v").textContent = share + "%";
    el("one-v").textContent = one;
    el("vis-v").textContent = visitors;
    root.querySelector(".bill-out").innerHTML = "<strong>" + Math.round(r.small) + (Math.round(r.small) === 1 ? " failed visit" : " failed visits") + "</strong><br>Releasing to everyone would have caused about <b>" + Math.round(r.full) +
      "</b>.<br>Chance you have seen at least one failure: <b>" + (pct > 99 ? "over 99" : Math.round(pct)) + "%</b>.";
  }
  root.addEventListener("input", draw);
  draw();
})();
