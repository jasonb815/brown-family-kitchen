// Filter chips on the Cookie Book page. The chips are hidden in the HTML
// and only shown here, so with JavaScript off every card is visible.
(function () {
  var group = document.querySelector(".cookie-filter");
  if (!group) return;
  var chips = group.querySelectorAll("button[data-filter]");
  var cards = document.querySelectorAll(".cookie-card[data-bake]");
  group.hidden = false;
  group.addEventListener("click", function (event) {
    var chip = event.target.closest("button[data-filter]");
    if (!chip) return;
    var wanted = chip.getAttribute("data-filter");
    chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c === chip)); });
    cards.forEach(function (card) {
      card.hidden = wanted !== "all" && card.getAttribute("data-bake") !== wanted;
    });
  });
})();
