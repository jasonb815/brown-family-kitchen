// Filter chips on the Cookie Book page. Each row (bake type, swap year) keeps
// its own choice and a card must match every row. The chips are hidden in the
// HTML and only shown here, so with JavaScript off every card is visible.
(function () {
  var groups = document.querySelectorAll(".cookie-filter[data-group]");
  var cards = document.querySelectorAll(".cookie-card");
  var wanted = {};
  function apply() {
    cards.forEach(function (card) {
      card.hidden = Object.keys(wanted).some(function (name) {
        return wanted[name] !== "all" && card.getAttribute("data-" + name) !== wanted[name];
      });
    });
  }
  groups.forEach(function (group) {
    var name = group.getAttribute("data-group");
    var chips = group.querySelectorAll("button[data-filter]");
    wanted[name] = "all";
    group.hidden = false;
    group.addEventListener("click", function (event) {
      var chip = event.target.closest("button[data-filter]");
      if (!chip) return;
      wanted[name] = chip.getAttribute("data-filter");
      chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c === chip)); });
      apply();
    });
  });
})();
