(() => {
  const canvas = document.getElementById("hcml-canvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const readout = document.getElementById("canvas-readout");
  const modeBtns = Array.from(document.querySelectorAll("[data-canvas-mode]"));
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let mode = "predict";
  let pointer = null; // {x, y} in math coords
  let t = 0;

  // Logical coordinate system matched to left column height
  const W = 368;
  const H = 296;
  const SCALE = 94;
  const CX = W * 0.5;
  const CY = H * 0.52;

  function toPx(mx, my) {
    return [CX + mx * SCALE, CY - my * SCALE];
  }
  function toMath(px, py) {
    return [(px - CX) / SCALE, (CY - py) / SCALE];
  }

  // Exact Euclidean projection onto K_pred = {y : ||y|| <= 1, y1 + y2 <= b}
  const B = 0.72;
  const disc = Math.sqrt(Math.max(0, 2 - B * B));
  // Exact chord endpoints where x + y = B intersects x^2 + y^2 = 1
  const P1 = [(B - disc) / 2, (B + disc) / 2];
  const P2 = [(B + disc) / 2, (B - disc) / 2];

  function projectPred(x, y) {
    const r = Math.hypot(x, y);
    const inDisk = r <= 1.0;
    const inHalf = x + y <= B;
    if (inDisk && inHalf) return [x, y];

    // Candidate 1: projection onto half-space line x + y = B
    const dHalf = (x + y - B) / 2;
    const hx = x - dHalf;
    const hy = y - dHalf;
    if (Math.hypot(hx, hy) <= 1.0 + 1e-9 && x + y > B) {
      return [hx, hy];
    }

    // Candidate 2: projection onto unit disk
    if (r > 1e-9) {
      const dx = x / r;
      const dy = y / r;
      if (dx + dy <= B + 1e-9) return [dx, dy];
    }

    // Candidate 3: nearest of the two chord intersection vertices P1, P2
    const d1 = Math.hypot(x - P1[0], y - P1[1]);
    const d2 = Math.hypot(x - P2[0], y - P2[1]);
    return d1 <= d2 ? [P1[0], P1[1]] : [P2[0], P2[1]];
  }

  // Sample mode: nonconvex annulus K_gen = {x : R_IN <= ||x|| <= R_OUT}
  const R_IN = 0.46;
  const R_OUT = 1.02;
  const N_PARTICLES = 42;
  const particles = [];

  function initParticles() {
    particles.length = 0;
    for (let i = 0; i < N_PARTICLES; i++) {
      // Deterministic Halton-like spread so it looks curated and clean
      const u1 = ((i * 0.6180339887) % 1);
      const u2 = ((i * 0.3819660113 + 0.17) % 1);
      // Target clusters along upper-left and lower-right arcs inside the ring
      const cluster = i % 3 === 0 ? -0.55 : 2.35;
      const targetAngle = cluster + (u1 - 0.5) * 1.45;
      const targetR = R_IN + 0.14 + u2 * (R_OUT - R_IN - 0.24);
      const startAngle = targetAngle + (u2 - 0.5) * 1.1;
      const startR = 1.25 + u1 * 0.35;
      particles.push({
        sx: startR * Math.cos(startAngle),
        sy: startR * Math.sin(startAngle),
        tx: targetR * Math.cos(targetAngle),
        ty: targetR * Math.sin(targetAngle),
        phase: (i / N_PARTICLES) * Math.PI * 2,
        speed: 0.45 + (i % 5) * 0.08,
      });
    }
  }
  initParticles();

  function setupDpr() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = W * dpr;
    canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  setupDpr();

  // Unified diagonal hatch pattern matching figures/prediction-map.svg (#c3cec7, 7px tile)
  const hatchTile = document.createElement("canvas");
  hatchTile.width = 7;
  hatchTile.height = 7;
  const hctx = hatchTile.getContext("2d");
  hctx.strokeStyle = "#c3cec7";
  hctx.lineWidth = 0.95;
  hctx.beginPath();
  hctx.moveTo(-1, 1); hctx.lineTo(1, -1);
  hctx.moveTo(0, 7);  hctx.lineTo(7, 0);
  hctx.moveTo(6, 8);  hctx.lineTo(8, 6);
  hctx.stroke();
  const excludedHatch = ctx.createPattern(hatchTile, "repeat");

  function drawExcludedLabel(x, y) {
    ctx.save();
    ctx.font = '400 11px "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 3.5;
    ctx.strokeText("Excluded", x, y);
    ctx.fillStyle = "#586662";
    ctx.fillText("Excluded", x, y);
    ctx.restore();
  }

  function drawAxes() {
    ctx.save();
    ctx.strokeStyle = "#efede7";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(16, CY);
    ctx.lineTo(W - 16, CY);
    ctx.moveTo(CX, 14);
    ctx.lineTo(CX, H - 14);
    ctx.stroke();
    ctx.restore();
  }

  function drawPredict() {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, W, H);
    drawAxes();

    // Subtle excluded half-space hatching inside unit circle
    const a1 = Math.atan2(P1[1], P1[0]);
    const a2 = Math.atan2(P2[1], P2[0]);
    const [p1x, p1y] = toPx(P1[0], P1[1]);
    const [p2x, p2y] = toPx(P2[0], P2[1]);

    // Excluded upper-right circular cap with unified diagonal hatch
    ctx.save();
    ctx.beginPath();
    ctx.arc(CX, CY, SCALE, -a1, -a2, false);
    ctx.closePath();
    ctx.fillStyle = excludedHatch;
    ctx.fill();
    ctx.restore();

    // Dashed guide arc around excluded cap
    ctx.save();
    ctx.strokeStyle = "#83968e";
    ctx.lineWidth = 1.1;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.arc(CX, CY, SCALE, -a1, -a2, false);
    ctx.stroke();
    ctx.restore();

    // Feasible clipped disk K
    ctx.save();
    ctx.beginPath();
    ctx.arc(CX, CY, SCALE, -a1, -a2, true);
    ctx.closePath();
    ctx.fillStyle = "#ebf3f0";
    ctx.fill();
    ctx.strokeStyle = "#1f5c57";
    ctx.lineWidth = 1.75;
    ctx.stroke();
    ctx.restore();

    // Unified "Excluded" label centered cleanly inside the excluded cap
    const [exX, exY] = toPx(0.51, 0.53);
    drawExcludedLabel(exX, exY);

    // Extended half-space line x + y = B
    const [l1x, l1y] = toPx(B - 1.35, 1.35);
    const [l2x, l2y] = toPx(1.35, B - 1.35);
    ctx.save();
    ctx.strokeStyle = "#9aa5a0";
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(l1x, l1y);
    ctx.lineTo(l2x, l2y);
    ctx.stroke();
    ctx.restore();

    // Subtle italic K label inside feasible set
    ctx.save();
    ctx.fillStyle = "#1f5c57";
    ctx.font = 'italic 22px Georgia, "Times New Roman", serif';
    const [kx, ky] = toPx(-0.34, -0.34);
    ctx.fillText("K", kx, ky);
    ctx.restore();

    // Proposal point: tracks pointer or gently glides outside K
    let yHat;
    if (pointer) {
      yHat = [pointer.x, pointer.y];
    } else if (reducedMotion) {
      yHat = [0.88, 0.78];
    } else {
      const ang = 0.65 + 0.42 * Math.sin(t * 0.55);
      const rad = 1.24 + 0.1 * Math.cos(t * 0.9);
      yHat = [rad * Math.cos(ang), rad * Math.sin(ang)];
    }

    const yStar = projectPred(yHat[0], yHat[1]);
    const [hx, hy] = toPx(yHat[0], yHat[1]);
    const [sx, sy] = toPx(yStar[0], yStar[1]);
    const dist = Math.hypot(yHat[0] - yStar[0], yHat[1] - yStar[1]);

    // Dashed projection segment
    if (dist > 0.015) {
      ctx.save();
      ctx.strokeStyle = "#a0462e";
      ctx.lineWidth = 1.5;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.moveTo(hx, hy);
      ctx.lineTo(sx, sy);
      ctx.stroke();
      ctx.restore();
    }

    // Proposal dot (copper)
    ctx.save();
    ctx.beginPath();
    ctx.arc(hx, hy, 5.2, 0, Math.PI * 2);
    ctx.fillStyle = dist > 0.015 ? "#a0462e" : "#1f5c57";
    ctx.fill();
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.restore();

    // Projected feasible diamond y* (pine-teal)
    ctx.save();
    ctx.translate(sx, sy);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = "#1f5c57";
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1.6;
    ctx.fillRect(-4.5, -4.5, 9, 9);
    ctx.strokeRect(-4.5, -4.5, 9, 9);
    ctx.restore();

    if (readout) {
      readout.textContent = dist > 0.015
        ? `‖y* − ŷ‖ = ${dist.toFixed(2)} · residual = 0.000`
        : `inside K · residual = 0.000`;
    }
  }

  function drawSample() {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, W, H);
    drawAxes();

    // Feasible annulus K = {R_IN <= r <= R_OUT}
    ctx.save();
    ctx.beginPath();
    ctx.arc(CX, CY, R_OUT * SCALE, 0, Math.PI * 2, false);
    ctx.arc(CX, CY, R_IN * SCALE, 0, Math.PI * 2, true);
    ctx.fillStyle = "#eaf1f6";
    ctx.fill();
    ctx.restore();

    // Inner excluded hole filled with unified diagonal hatch
    ctx.save();
    ctx.beginPath();
    ctx.arc(CX, CY, R_IN * SCALE, 0, Math.PI * 2);
    ctx.fillStyle = excludedHatch;
    ctx.fill();
    ctx.restore();

    // Outer & inner boundaries (solid feasible-set boundary matching generation-law.svg)
    ctx.save();
    ctx.strokeStyle = "#245577";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(CX, CY, R_OUT * SCALE, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(CX, CY, R_IN * SCALE, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // Unified "Excluded" label
    drawExcludedLabel(CX, CY);

    // Flowing feasible samples strictly inside K
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      const wobble = reducedMotion ? 0 : 0.032 * Math.sin(t * p.speed + p.phase);
      const angOff = reducedMotion ? 0 : 0.045 * Math.cos(t * p.speed * 0.7 + p.phase);
      let x = p.tx;
      let y = p.ty;
      const r0 = Math.hypot(x, y);
      const a0 = Math.atan2(y, x) + angOff;
      const r = Math.min(R_OUT - 0.06, Math.max(R_IN + 0.06, r0 + wobble));
      x = r * Math.cos(a0);
      y = r * Math.sin(a0);

      // Gentle cursor repulsion kept strictly inside annulus
      if (pointer) {
        const dx = x - pointer.x;
        const dy = y - pointer.y;
        const d = Math.hypot(dx, dy);
        if (d < 0.42 && d > 0.001) {
          const push = (0.42 - d) * 0.35;
          x += (dx / d) * push;
          y += (dy / d) * push;
          const rn = Math.hypot(x, y);
          const rc = Math.min(R_OUT - 0.05, Math.max(R_IN + 0.05, rn));
          x = (x / rn) * rc;
          y = (y / rn) * rc;
        }
      }

      const [px, py] = toPx(x, y);
      ctx.beginPath();
      ctx.arc(px, py, 3.1, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(36, 85, 119, 0.85)";
      ctx.fill();
    }

    if (readout) {
      readout.textContent = `${N_PARTICLES}/${N_PARTICLES} valid · supp(p) ⊆ K`;
    }
  }

  function frame() {
    t += 0.025;
    if (mode === "predict") drawPredict();
    else drawSample();
    if (!reducedMotion) requestAnimationFrame(frame);
  }

  function setMode(next) {
    mode = next;
    modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.canvasMode === mode)));
    if (reducedMotion) {
      if (mode === "predict") drawPredict();
      else drawSample();
    }
  }

  modeBtns.forEach((b) => b.addEventListener("click", () => setMode(b.dataset.canvasMode)));

  function updatePointer(ev) {
    const rect = canvas.getBoundingClientRect();
    const px = ((ev.clientX - rect.left) / rect.width) * W;
    const py = ((ev.clientY - rect.top) / rect.height) * H;
    const [mx, my] = toMath(px, py);
    pointer = { x: Math.max(-1.45, Math.min(1.45, mx)), y: Math.max(-1.12, Math.min(1.12, my)) };
    if (reducedMotion) {
      if (mode === "predict") drawPredict();
      else drawSample();
    }
  }

  canvas.addEventListener("pointermove", updatePointer);
  canvas.addEventListener("pointerdown", updatePointer);
  canvas.addEventListener("pointerleave", () => { pointer = null; });

  setMode("predict");
  frame();
})();
