(() => {
  const nav = document.getElementById("formula-views");
  if (!nav) return;

  const reference = nav.parentElement;
  const mobileMenu = reference.querySelector(".guide-toc-mobile");
  const menuLinks = [...reference.querySelectorAll(".formula-toc a, .comparison-tabs a")];
  const linksFor = (menu, selector = "a") => [...(menu?.querySelectorAll(selector) ?? [])].map((link) => ({
    link,
    links: menuLinks.filter((item) => item.hash === link.hash),
    panel: document.getElementById(link.hash.slice(1)),
  }));
  const jumps = linksFor(nav, ".formula-group-links a");
  const views = linksFor(nav, "[data-formula-view]").map((view) => ({
    ...view,
    choices: linksFor(view.link.nextElementSibling, ":scope > a"),
    selectedChoice: null,
  }));
  let linkedFormula;

  function setVisible(entries, selected, current = "location") {
    for (const { links, panel } of entries) {
      panel.hidden = panel !== selected;
      for (const link of links) {
        if (panel === selected) link.setAttribute("aria-current", current);
        else link.removeAttribute("aria-current");
      }
    }
  }

  function selectLocation({ focusTarget = false, scroll = true } = {}) {
    const target = document.getElementById(window.location.hash.slice(1));
    const view = views.find(({ panel }) => panel.contains(target)) ?? views[0];
    const choice = view.choices.find(({ panel }) => panel.contains(target))
      ?? (target && view.selectedChoice) ?? view.choices[0];
    setVisible(views, view.panel, "page");
    for (const item of views) {
      for (const { nextElementSibling: submenu } of item.links) {
        if (submenu) submenu.hidden = item !== view;
      }
    }
    if (choice) {
      view.selectedChoice = choice;
      setVisible(view.choices, choice.panel);
      for (const item of view.choices) {
        for (const { nextElementSibling: submenu } of item.links) {
          if (submenu?.classList.contains("formula-group-links")) submenu.hidden = item !== choice;
        }
      }
    }
    const activeJump = target && jumps.find(({ panel }) => panel.contains(target));
    for (const jump of jumps) {
      for (const link of jump.links) {
        if (jump === activeJump) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    }
    linkedFormula?.classList.remove("is-linked");
    linkedFormula = target?.closest(".formula-entry");
    linkedFormula?.classList.add("is-linked");

    for (let detail = target?.closest("details"); detail; detail = detail.parentElement.closest("details")) {
      detail.open = true;
    }
    if (!scroll || !target) return;

    // A chapter change starts at the top; a formula link scrolls to the exact equation.
    if (target === view.panel || target === choice?.panel) {
      if (reference.getBoundingClientRect().top < 0) reference.scrollIntoView({ behavior: "instant" });
      if (focusTarget) target.focus({ preventScroll: true });
    } else {
      if (focusTarget && target.hasAttribute("tabindex")) target.focus({ preventScroll: true });
      target.scrollIntoView({ behavior: "instant" });
    }
  }

  reference.addEventListener("click", (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (
      !link || event.defaultPrevented || event.button !== 0
      || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey
      || !document.getElementById(link.hash.slice(1))
    ) return;

    event.preventDefault();
    const view = views.find((entry) => entry.links.includes(link));
    const choice = view?.selectedChoice ?? view?.choices[0];
    const hash = choice?.link.hash ?? link.hash;
    if (window.location.hash !== hash) window.history.pushState(null, "", hash);
    if (mobileMenu.contains(link)) mobileMenu.open = false;
    selectLocation({ focusTarget: event.detail === 0 });
  });

  window.addEventListener("hashchange", () => selectLocation());
  selectLocation({ scroll: false });
  // Wait for math and fonts before positioning links into a long list of formulas.
  const initialHash = window.location.hash;
  if (initialHash) {
    window.addEventListener("load", async () => {
      await document.fonts.ready;
      if (window.location.hash === initialHash) selectLocation();
    }, { once: true });
  }
})();
