(() => {
  const guide = document.querySelector(".guide-layout");
  if (!guide) return;

  const contents = guide.querySelector(".guide-toc-mobile");
  const links = [...guide.querySelectorAll(".guide-toc-sub a")];

  function markSection() {
    for (const link of links) {
      if (link.hash === window.location.hash) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }

  guide.addEventListener("click", (event) => {
    const link = event.target.closest(".guide-toc-sub a");
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    const heading = document.getElementById(link.hash.slice(1));
    if (!heading) return;
    if (contents.contains(link)) contents.open = false;
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
  });

  window.addEventListener("hashchange", markSection);
  markSection();
})();
