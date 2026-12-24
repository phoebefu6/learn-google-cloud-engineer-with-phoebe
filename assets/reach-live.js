/* If someone took over the service: each attempt is allowed only if the chosen identity holds the permission it needs, on that resource. */
(function () {
  var VIEWER = ["storage.objects.get", "storage.objects.list"];
  var IDENTITIES = [
    { id: "editor", name: "Default identity with the Editor role", grants: [{ on: "project", can: VIEWER.concat(["storage.objects.create", "run.services.delete", "compute.instances.create"]) }] },
    { id: "project", name: "Own identity, read files across the project", grants: [{ on: "project", can: VIEWER }] },
    { id: "bucket", name: "Own identity, read files in one bucket", grants: [{ on: "stock", can: VIEWER }] },
    { id: "none", name: "Own identity, no roles yet", grants: [] }
  ];
  var ATTEMPTS = [
    { name: "Read the stock file (the only thing it needs)", need: "storage.objects.get", on: "stock" },
    { name: "Change the stock file", need: "storage.objects.create", on: "stock" },
    { name: "Read staff files in another bucket", need: "storage.objects.get", on: "staff" },
    { name: "Delete the service", need: "run.services.delete", on: "run" },
    { name: "Start virtual machines on your bill", need: "compute.instances.create", on: "compute" }
  ];
  function compute(id) {
    var who = IDENTITIES.filter(function (i) { return i.id === id; })[0];
    return ATTEMPTS.map(function (a) {
      return who.grants.some(function (g) { return (g.on === "project" || g.on === a.on) && g.can.indexOf(a.need) >= 0; });
    });
  }
  if (typeof module !== "undefined") { module.exports = compute; return; }
  var root = document.getElementById("reach");
  if (!root) return;
  root.innerHTML = "<h4>Someone takes over Part Finder. What can they do?</h4>" + IDENTITIES.map(function (i, n) {
    return '<label class="bill-row"><input type="radio" name="reach" value="' + i.id + '"' + (n ? "" : " checked") + "><span>" + i.name + "</span></label>";
  }).join("") + '<div class="bill-out" aria-live="polite"></div><p class="bill-foot">Worked out from the permissions each role holds and where it was granted. Only the permissions needed for these five attempts are modelled.</p>';
  function draw() {
    var ok = compute(root.querySelector("input:checked").value), extra = ok.slice(1).filter(Boolean).length;
    root.querySelector(".bill-out").innerHTML = "<strong>" + extra + " of 4</strong> harmful attempts work<br>" + ATTEMPTS.map(function (a, i) {
      return (ok[i] ? "<b>Allowed</b> · " : "Refused · ") + a.name;
    }).join("<br>");
  }
  root.addEventListener("change", draw);
  draw();
})();
