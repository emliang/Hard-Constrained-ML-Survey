// Enhance only the two overview figures. Guide pages keep the original SVGs.
(() => {
  "use strict";
  const pair = document.querySelector(".overview-pair");
  const framesUrl = document.currentScript.dataset.frames;
  const compact = matchMedia("(max-width: 560px)");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");

  async function load(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error("Could not load " + url);
    return response;
  }

  async function figure(img) {
    const source = await (await load(img.src)).text();
    const svg = new DOMParser().parseFromString(source, "image/svg+xml").documentElement;
    const view = svg.getAttribute("viewBox");
    const groups = Array.from(svg.querySelectorAll("[data-compact-transform]"),
      g => [g, g.getAttribute("transform")]);
    svg.removeAttribute("height");
    svg.setAttribute("width", "100%");
    svg.style.display = "block";
    function resize() {
      svg.setAttribute("viewBox", compact.matches ? svg.dataset.compactViewbox : view);
      for (const [g, normal] of groups)
        g.setAttribute("transform", compact.matches ? g.dataset.compactTransform : normal);
    }
    resize();
    compact.addEventListener("change", resize);
    return svg;
  }

  async function init() {
    const images = pair.querySelectorAll("picture img");
    const [left, right, frames] = await Promise.all([
      figure(images[0]), figure(images[1]), load(framesUrl).then(r => r.json())
    ]);
    // Both original diagrams use (140,108) as origin, 36 units per coordinate.
    const plane = left.querySelector("#decision-plane");
    const point = plane.querySelector("#returned-decision");
    const line = plane.querySelector(".leader");
    const label = plane.querySelector(".label.warm");
    left.querySelector("desc").textContent = "The prediction (2.3, 0.7) projects onto (1.3, -0.3) on the straight boundary.";
    const path = line.cloneNode();
    path.setAttribute("stroke-dasharray", "4 3");
    path.setAttribute("d", "M222.8 82.8 L186.8 118.8");
    point.before(path);
    const cloud = right.querySelector("#returned-samples");
    right.querySelector("desc").textContent = "100 particles from the annulus benchmark, shown at initialization and after each of 35 reflected flow updates.";
    const dots = frames[0].map(() => cloud.firstElementChild.cloneNode());
    cloud.replaceChildren(...dots);
    right.querySelector(".label.blue").textContent = "Reflected flow";

    // Isolate the two SVG style sheets and their identically named hatch patterns.
    [left, right].forEach((svg, i) => {
      images[i].closest(".fig-canvas").attachShadow({mode: "open"}).append(svg);
    });
    const toggle = document.createElement("button");
    toggle.className = "motion-toggle";
    toggle.type = "button";
    pair.querySelector("figure:last-child figcaption").append(toggle);

    let step = -1;
    function draw(progress) {
      // Animate the displacement of a single projection, not solver iterates.
      const x = 222.8 - 36 * progress, y = 82.8 + 36 * progress;
      point.setAttribute("transform", "translate(" + (x - 158) + " " + (y - 144) + ")");
      line.setAttribute("d", "M" + x + " " + y + " L224 160 H249");
      const phase = progress === 1 ? "Final decision" : progress === 0 ? "Prediction" : "Projection";
      if (label.textContent !== phase) label.textContent = phase;
      const next = Math.floor(progress * (frames.length - 1));
      if (step === next) return;
      step = next;
      // Never interpolate across the hole or blend the final frame back to the prior.
      frames[step].forEach(([a, b], i) => {
        dots[i].setAttribute("cx", 140 + 36 * a);
        dots[i].setAttribute("cy", 108 - 36 * b);
      });
    }
    const cycle = 7000;
    let elapsed = 0, last, request, paused = reduced.matches, visible = false;
    function tick(now) {
      if (last !== undefined) elapsed = (elapsed + now - last) % cycle;
      last = now;
      draw(Math.max(0, Math.min(1, (elapsed - 800) / 4500)));
      request = requestAnimationFrame(tick);
    }
    function update() {
      cancelAnimationFrame(request);
      last = undefined;
      toggle.textContent = paused ? "Play both" : "Pause both";
      if (visible && !paused && !document.hidden) request = requestAnimationFrame(tick);
    }
    toggle.onclick = () => { paused = !paused; update(); };
    reduced.addEventListener("change", () => {
      paused = reduced.matches;
      elapsed = 0;
      draw(paused ? 1 : 0);
      update();
    });
    document.addEventListener("visibilitychange", update);
    draw(paused ? 1 : 0);
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    }).observe(pair);
  }
  init().catch(error => console.error("Overview animation unavailable", error));
})();
