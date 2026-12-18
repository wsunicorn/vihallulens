// 3D scenes of the defence deck (s*) and the poster (p*). Sizes are in pixels: the deck uses
// 144 px per inch on a 1920 x 1080 page, the poster 2.4 px per mm. Text is added later by the
// builders at the exported anchors, except the sentences printed on the tilted pages of s7.
const C = ["#0B7F7C", "#D98200", "#C23B2A"], INK = "#18202E", BLUE = "#153898", VIOLET = "#6B4FA0";
// Illustrative shares of attention over the four sentences (same numbers as the thesis example).
const V = [[6, 9, 71, 14], [5, 8, 29, 58], [24, 27, 26, 23]];
const SENT = [["Vịnh Hạ Long ở", "tỉnh Quảng Ninh"], ["Vịnh gồm 1.969", "hòn đảo lớn nhỏ"], ["UNESCO công nhận", "lần đầu năm 1994"],
  ["UNESCO công nhận", "lần hai năm 2000"]];
const PAGE = [1920, 1080];

const sheet = (e, g, w, d, y, o = {}) => {
  e.box(w, 0.07, d, o.c || "#FFFFFF", o.x || 0, y, o.z || 0, 0.03, g);
  for (let k = 0; k < (o.ln || 0); k++)
    e.box(w * (0.72 - (k % 3) * 0.1), 0.02, d * 0.06, k === o.hit ? C[0] : "#B9C3CE", (o.x || 0) - w * (0.05 + (k % 3) * 0.05), y + 0.045,
      (o.z || 0) - d * 0.36 + (k * d * 0.72) / (o.ln - 1), 0.01, g);
};

const arrow = (e, px, py, s = 1, c = "#6E7A8C") => {
  const { T } = e, g = e.G(px, py);
  e.box(0.55 * s, 0.14, 0.2 * s, c, -0.2 * s, 0.16, 0, 0.04, g);
  const t = new T.Shape(); t.moveTo(0, -0.32 * s); t.lineTo(0.5 * s, 0); t.lineTo(0, 0.32 * s);
  const m = new T.Mesh(new T.ExtrudeGeometry(t, { depth: 0.14, bevelEnabled: false }), e.M(c));
  m.rotation.x = -Math.PI / 2; m.position.set(0.06 * s, 0.09, 0); m.castShadow = true; g.add(m);
};

// Front-facing slabs: [group, x, y, width, height, colour, depth] in page pixels.
const slabs = (list) => (e) => {
  e.per(); e.plane(0.24, true, -0.35);
  for (const [g, x, y, w, h, c, d = 0.3] of list) {
    e.grp(g);
    const s = (30 - d) / 30; // keep the front face at the asked size and place
    e.box(w * e.pw * s, h * e.pw * s, d, c, e.X(x + w / 2) * s, e.Y(y + h / 2) * s, d / 2, 0.09);
  }
};

// Pipeline: input pages, 28 layers with one read out, 32 x 6 features, three labels.
const flow = (e, xs, cy, sc, arrowScale) => {
  const g0 = e.G(xs[0], cy, sc);
  for (let k = 0; k < 3; k++) sheet(e, g0, 1.9, 2.4, 0.1 + k * 0.42, { c: ["#fff", "#EAF0F3", "#fff"][k], x: k * 0.16, z: -k * 0.08, ln: k === 2 ? 6 : 0, hit: 2 });
  const g1 = e.G(xs[1], cy, sc);
  for (let k = 0; k < 28; k++)
    e.box(2.5, 0.068, 2.5, k === 17 ? e.M("#FFC233", { emissive: "#E89A00", emissiveIntensity: 0.35 }) : e.mix("#1B2A49", "#2350C4", k / 27), 0, 0.06 + k * 0.102, 0, 0.03, g1);
  e.box(1.5, 0.09, 0.16, "#E89A00", 2.0, 0.06 + 17 * 0.102, 0, 0.03, g1);
  e.anchor("hook", g1, 2.45, 2.4, 0);
  const g2 = e.G(xs[2], cy, sc);
  e.box(3.1, 0.12, 1.8, "#fff", 0, 0.06, 0, 0.05, g2);
  for (let a = 0; a < 8; a++) for (let b = 0; b < 4; b++) {
    const h = 0.25 + (((a * 7 + b * 5) % 9) / 9) * 1.5;
    e.box(0.27, h, 0.27, e.mix("#BFE0DD", C[0], h / 1.7), -1.26 + a * 0.36, 0.12 + h / 2, -0.6 + b * 0.4, 0.04, g2);
  }
  const g3 = e.G(xs[3], cy, sc);
  C.forEach((c, k) => e.box(2.0, 0.62, 0.72, c, 0, 0.31, (k - 1) * 0.95, 0.14, g3));
  if (arrowScale) [10, 30, 10].forEach((d, k) => arrow(e, (xs[k] + xs[k + 1]) / 2 + d * arrowScale, cy + 10 * arrowScale, sc * 0.85));
};

// Memory drawn to scale inside a 16 GB glass box: n sheets that add up to gb.
const tank = (e, key, px, py, n, c, gb, sc = 1, base = null) => {
  const { T } = e, g = e.G(px, py, sc), u = 0.2, h = (gb * u) / n, a = 1.55, t = 16 * u;
  for (let k = 0; k < n; k++) {
    const over = (k + 1) * h > t, low = base && (k + 0.5) * h < base[0] * u;
    e.box(2.7, h * 0.8, 2.7, over ? C[2] : low ? base[1] : c, over ? Math.sin(k * 2) * 0.13 : 0, h * (k + 0.5), 0, 0.03, g);
  }
  const glass = e.box(3.1, t, 3.1, new T.MeshPhysicalMaterial({ color: "#9DB9DC", transparent: true, opacity: 0.2, roughness: 0.1, depthWrite: false }), 0, t / 2, 0, 0.04, g);
  glass.castShadow = glass.receiveShadow = false;
  const bar = (p, q) => {
    const A = new T.Vector3(...p), B = new T.Vector3(...q), m = new T.Mesh(new T.CylinderGeometry(0.024, 0.024, A.distanceTo(B), 8), new T.MeshBasicMaterial({ color: BLUE }));
    m.position.copy(A).add(B).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), B.sub(A).normalize()); g.add(m);
  };
  for (const y of [0, t]) { bar([-a, y, a], [a, y, a]); bar([a, y, a], [a, y, -a]); bar([-a, y, -a], [a, y, -a]); bar([-a, y, -a], [-a, y, a]); }
  for (const [x, z] of [[a, a], [-a, a], [a, -a], [-a, -a]]) bar([x, 0, z], [x, t, z]);
  e.anchor(key, g, 0, Math.max(gb * u, t), 0);
};

// 10 x 10 board; the first n tiles stand up.
const board = (e, px, py, n, c, sc, base = "#fff", off = "#D5DCE2") => {
  const g = e.G(px, py, sc);
  e.box(4.5, 0.16, 4.5, base, 0, 0.08, 0, 0.08, g);
  for (let k = 0; k < 100; k++) {
    const r = Math.floor(k / 10), q = k % 10, on = k < n;
    e.box(0.34, on ? 0.3 : 0.08, 0.34, on ? c : off, -1.89 + q * 0.42, 0.16 + (on ? 0.15 : 0.04), -1.89 + r * 0.42, 0.05, g);
  }
};

// Eleven readings, each with one passage taken out.
const readings = (e, x0, dx, y, w, d) => {
  for (let k = 0; k < 11; k++) {
    const g = e.G(x0 + k * dx, y); sheet(e, g, w, d, 0.06 + k * 0.04, { ln: 5 });
    e.box(w * 0.77, 0.05, d * 0.12, C[1], -0.02, 0.11 + k * 0.04, d * (-0.36 + (k % 5) * 0.18), 0.02, g);
  }
};

const columns = (e, xs, cy) => xs.forEach((px, i) => {
  const g = e.G(px, cy);
  e.box(4.9, 0.24, 1.7, "#FFFFFF", 0, 0.12, 0, 0.1, g); e.box(4.9, 0.06, 1.7, C[i], 0, 0, 0, 0.03, g);
  V[i].forEach((v, k) => {
    const h = v * 0.052, x = -1.74 + k * 1.16;
    e.box(0.84, h, 0.84, e.mix("#DCE4E8", C[i], v > 40 ? 1 : Math.min(0.62, v / 48 + 0.1)), x, 0.24 + h / 2, 0, 0.1, g);
    e.anchor(`v${i}${k}`, g, x, h + 0.24, 0); e.anchor(`n${i}${k}`, g, x, 0, 0.85);
  });
});

const document3d = (e, px, py, sc) => {
  const g = new e.T.Group(); g.position.set(e.X(px), e.Y(py), 0); g.scale.setScalar(sc); g.rotation.set(-0.16, -0.42, 0.03); e.S.children.includes(g) || e.put(g, g.position.x, g.position.y, 0);
  e.box(4.4, 6.6, 0.12, "#EDF1F4", 0.35, -0.25, -0.75, 0.06, g); e.box(4.4, 6.6, 0.12, "#F7F9FA", 0.17, -0.12, -0.4, 0.06, g); e.box(4.4, 6.6, 0.14, "#FFFFFF", 0, 0, 0, 0.06, g);
  for (let k = 0; k < 9; k++) {
    const y = 2.7 - k * 0.68;
    if (k === 4) {
      e.box(4.4, 0.82, 0.26, C[0], -0.35, y, 1.15, 0.1, g); e.box(3.4, 0.1, 0.05, "#fff", -0.5, y + 0.14, 1.3, 0.02, g); e.box(2.5, 0.1, 0.05, "#fff", -0.95, y - 0.14, 1.3, 0.02, g);
    } else e.box([3.6, 3.3, 3.7, 3.1, 0, 3.4, 3.6, 3.0, 3.5][k], 0.16, 0.05, "#C5CED7", [-0.05, -0.2, 0, -0.3, 0, -0.15, -0.05, -0.35, -0.1][k], y, 0.09, 0.02, g);
  }
};

const pearl = (e, c, ir = 1) => new e.T.MeshPhysicalMaterial({ color: c, roughness: 0.14, metalness: 0.04, iridescence: ir, iridescenceIOR: 1.45,
  iridescenceThicknessRange: [260, 780], clearcoat: 1, clearcoatRoughness: 0.06 });

// Covers. Rule: the 3D shapes carry no text; every word and number is flat text added by the builder.
// "thanh": front-facing pearl bars, one per sentence, as long as its share of attention (px per percent: 3.75).
const BAR = { x: 1534, ys: [310, 454, 598, 742], h: 40, k: 3.75 };
const coverBars = (e) => {
  e.per(); e.plane(0.16, true, -0.5); e.S.environmentIntensity = 1.0;
  V[0].forEach((v, k) => {
    const d = 0.4, s = (30 - d) / 30, w = v * BAR.k, hit = v > 40;
    e.box(w * e.pw * s, BAR.h * e.pw * s, d, pearl(e, hit ? "#239A92" : "#C9D6EE", hit ? 0.5 : 1), e.X(BAR.x + w / 2) * s, e.Y(BAR.ys[k]) * s, d / 2, 0.16);
  });
};
// "cot" and "ngoc": a plate with four columns, matte colours or pearl.
const coverColumns = (pearly) => (e) => {
  e.iso(4.3, [6, 6.2, 16]); e.plane(0.22);
  if (pearly) e.S.environmentIntensity = 1.0;
  const g = e.G(1450, 700, 0.98);
  e.box(4.9, 0.24, 1.7, "#FFFFFF", 0, 0.12, 0, 0.1, g); e.box(4.9, 0.06, 1.7, C[0], 0, 0, 0, 0.03, g);
  V[0].forEach((v, k) => {
    const h = 0.2 + v * 0.05, x = -1.74 + k * 1.16, hit = v > 40;
    const m = pearly ? pearl(e, hit ? "#239A92" : "#C9D6EE", hit ? 0.5 : 1) : e.mix("#DCE4E8", C[0], hit ? 1 : Math.min(0.62, v / 48 + 0.1));
    e.box(0.84, h, 0.84, m, x, 0.24 + h / 2, 0, 0.1, g);
    e.anchor(`v${k}`, g, x, h + 0.24, 0); e.anchor(`n${k}`, g, x, 0, 0.85);
  });
};

// Page 7: three rows (A, C, B), each a plate with four columns; illustrative shares V.
const chunkRows = (e, px, ys, sc) => ys.forEach((py, i) => {
  e.grp(i); const g = e.G(px, py, sc);
  e.box(4.9, 0.2, 1.25, "#FFFFFF", 0, 0.1, 0, 0.08, g); e.box(4.9, 0.05, 1.25, C[i], 0, 0, 0, 0.03, g);
  V[i].forEach((v, k) => {
    const h = 0.08 + v * 0.019, x = -1.74 + k * 1.16;
    e.box(0.8, h, 0.8, e.mix("#DCE4E8", C[i], v > 40 ? 1 : Math.min(0.62, v / 48 + 0.1)), x, 0.2 + h / 2, 0, 0.1, g);
    e.anchor(`v${i}${k}`, g, x, h + 0.2, 0); e.anchor(`n${i}${k}`, g, x, 0.1, 0.66);
  });
});

// Abstract covers (no data, no text): glass, pearl and threads of light.
const glassM = (e, c, op = 0.3) => new e.T.MeshPhysicalMaterial({ color: c, roughness: 0.04, transparent: true, opacity: op, iridescence: 1,
  iridescenceIOR: 1.4, iridescenceThicknessRange: [200, 820], clearcoat: 1, clearcoatRoughness: 0.03, depthWrite: false, side: e.T.DoubleSide });
const halo = (e, c, size, x, y, z, a = 0.85, p) => {
  const cv = document.createElement("canvas"); cv.width = cv.height = 256;
  const g = cv.getContext("2d"), col = new e.T.Color(c), rgb = [col.r, col.g, col.b].map((v) => Math.round(v * 255)).join(",");
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(0.25, `rgba(${rgb},${a * 0.4})`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const t = new e.T.CanvasTexture(cv); t.colorSpace = e.T.SRGBColorSpace;
  const s = new e.T.Sprite(new e.T.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); s.scale.set(size, size, 1); s.position.set(x, y, z);
  (p || e.S).add(s); return s;
};
const thread = (e, pts, r, c, op = 1, p, top = false) => {
  const curve = new e.T.CatmullRomCurve3(pts.map((v) => new e.T.Vector3(...v)));
  const m = new e.T.Mesh(new e.T.TubeGeometry(curve, 160, r, 12, false),
    new e.T.MeshBasicMaterial({ color: c, transparent: op < 1 || top, opacity: op, depthWrite: op >= 1 && !top, depthTest: !top }));
  if (top) m.renderOrder = 10;
  (p || e.S).add(m); return m;
};
const edges = (e, m, p, op = 0.9) => {
  const l = new e.T.LineSegments(new e.T.EdgesGeometry(m.geometry), new e.T.LineBasicMaterial({ color: "#FFFFFF", transparent: true, opacity: op }));
  l.position.copy(m.position); l.rotation.copy(m.rotation); l.scale.copy(m.scale); (p || e.S).add(l); return l;
};
const sparkles = (e, n, rx, ry, seed, p) => {
  let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < n; k++) {
    const x = (rnd() - 0.5) * 2 * rx, y = (rnd() - 0.5) * 2 * ry, z = (rnd() - 0.5) * 3, r = 0.02 + rnd() * 0.04;
    const m = new e.T.Mesh(new e.T.SphereGeometry(r, 16, 12), new e.T.MeshBasicMaterial({ color: "#FFFFFF" })); m.position.set(x, y, z); p.add(m);
    halo(e, rnd() > 0.5 ? "#9FE3DA" : "#C9B8F2", r * 14, x, y, z, 0.5, p);
  }
};

// Abstract covers are built around a group at (o.x, o.y) page px, scaled by o.s, so the deck and the poster share them.
const centre = (e, o, rot) => {
  const g = new e.T.Group(); g.position.set(e.X(o.x), e.Y(o.y), 0); g.scale.setScalar(o.s || 1);
  if (rot) g.rotation.set(...rot);
  e.S.add(g); return g;
};

// A: a constellation. A pearl (the model) with threads to floating glass tiles; one thread is bright.
const coverStars = (o) => (e) => {
  e.per(); e.S.environmentIntensity = 0.8;
  const g = centre(e, o), O = [0, 0, 0];
  const core = new e.T.Mesh(new e.T.SphereGeometry(0.95, 96, 64), pearl(e, "#AFC0F2", 1)); g.add(core);
  halo(e, "#B9C8FF", 4.2, 0, 0, -0.6, 0.45, g);
  const ring = new e.T.Mesh(new e.T.TorusGeometry(2.75, 0.016, 12, 240), new e.T.MeshBasicMaterial({ color: "#93A4DC", transparent: true, opacity: 0.85 }));
  ring.rotation.set(1.18, 0.22, 0.1); g.add(ring);
  const N = 7;
  for (let k = 0; k < N; k++) {
    const a = (k / N) * Math.PI * 2 + 0.35, hit = k === 1;
    const p = new e.T.Vector3(Math.cos(a) * 2.75, 0, Math.sin(a) * 2.75).applyEuler(ring.rotation);
    const tile = new e.T.Mesh(new e.T.BoxGeometry(0.9, 0.6, 0.06), hit ? pearl(e, "#2FB3A6", 0.6) : glassM(e, "#C9D4FF", 0.38));
    tile.position.copy(p); tile.rotation.set(0.25 * Math.sin(k), 0.5 * Math.cos(k * 1.7), 0.3 * Math.sin(k * 2.3)); g.add(tile);
    if (!hit) edges(e, tile, g);
    const mid = p.clone().multiplyScalar(0.5).add(new e.T.Vector3(0, 0.35, 0.4));
    if (hit) {
      thread(e, [O, mid.toArray(), p.toArray()], 0.035, "#1FA396", 1, g);
      thread(e, [O, mid.toArray(), p.toArray()], 0.11, "#7FE0D4", 0.22, g);
      halo(e, "#5FD6C8", 1.9, p.x, p.y, p.z + 0.1, 0.8, g);
    } else thread(e, [O, mid.toArray(), p.toArray()], 0.008, "#AAB6DE", 0.75, g);
  }
  sparkles(e, 16, 3.6, 3.4, 3, g);
};

// B: a lens. Glass panes float behind a large lens; light from one pane is focused to a bright point.
const coverLens = (o) => (e) => {
  e.per(); e.S.environmentIntensity = 0.85;
  const g0 = centre(e, o), g = new e.T.Group(); g.rotation.y = -0.55; g0.add(g);
  const ys = [1.9, 0.95, 0, -0.95, -1.9];
  ys.forEach((y, k) => {
    const hit = k === 2, m = new e.T.Mesh(new e.T.BoxGeometry(0.06, 0.78, 1.35), hit ? pearl(e, "#2FB3A6", 0.6) : glassM(e, "#C9D4FF", 0.36));
    m.position.set(2.6 + Math.abs(y) * 0.18, y, -0.15 * k); m.rotation.z = -y * 0.05; g.add(m);
    if (hit) halo(e, "#5FD6C8", 2.0, 2.6, 0, 0, 0.7, g); else edges(e, m, g);
  });
  const lens = new e.T.Mesh(new e.T.SphereGeometry(1.6, 96, 64), glassM(e, "#D6DEFF", 0.34)); lens.scale.set(0.2, 1, 1); g.add(lens);
  const rim = new e.T.Mesh(new e.T.TorusGeometry(1.6, 0.05, 24, 200), pearl(e, "#E6E9FF", 1)); rim.rotation.y = Math.PI / 2; g.add(rim);
  const F = [-2.6, 0, 0];
  for (const [y, z] of [[0.36, 0.6], [-0.36, 0.6], [0.36, -0.6], [-0.36, -0.6], [0, 0]]) {
    thread(e, [[2.55, y, z], [0, y * 2.6, z * 1.4], F], 0.014, "#1FA396", 1, g);
    thread(e, [[2.55, y, z], [0, y * 2.6, z * 1.4], F], 0.06, "#7FE0D4", 0.18, g);
  }
  ys.filter((_, k) => k !== 2).forEach((y) => thread(e, [[2.55, y, 0], [1.2, y * 0.9, 0], [0.05, y * 0.8, 0]], 0.006, "#AAB6DE", 0.7, g));
  const focus = new e.T.Mesh(new e.T.SphereGeometry(0.2, 48, 32), pearl(e, "#BFF3EC", 0.6)); focus.position.set(...F); g.add(focus);
  halo(e, "#5FD6C8", 1.8, F[0], F[1], F[2], 0.9, g);
  sparkles(e, 14, 3.8, 3.2, 11, g0);
};

export const SCENES = {
  // abstract covers: A on the cover, B on the closing page; p_* are the same objects for the poster header
  b_sao: { size: PAGE, build: coverStars({ x: 1430, y: 540 }) },
  b_kinh: { size: PAGE, build: coverLens({ x: 1440, y: 540 }) },
  m_thanh: { size: PAGE, build: coverBars },
  m_cot: { size: PAGE, build: coverColumns(false) },
  m_ngoc: { size: PAGE, build: coverColumns(true) },
  // page 9: the four steps, and memory to scale in a 16 GB box (right box: 5,3 GB of weights at the bottom)
  m_quy: { size: PAGE, ext: 18, build(e) { e.iso(5.6, [8, 7, 16]); e.plane(0.3); flow(e, [274, 742, 1210, 1627], 440, 0.62, 0); } },
  m_nho: { size: PAGE, build(e) { e.iso(7.0, [8, 6.2, 16]); e.plane(0.3); tank(e, "a", 330, 875, 28, "#E9B3AB", 26.3, 0.58); e.grp(1); tank(e, "b", 700, 875, 16, C[0], 8.4, 0.58, [5.3, "#3A5BB8"]); } },
  m_chunk: { size: PAGE, build(e) { e.iso(5.2, [6, 6.5, 16]); e.plane(0.28); chunkRows(e, 1215, [560, 735, 910], 0.78); } },
  // ------------------------------------------------------------------------------------- deck
  s1: { size: PAGE, build(e) { e.per(); e.plane(0.2, true, -2.6); document3d(e, 1535, 545, 0.94); } },
  s2: { size: PAGE, build: slabs([
    [0, 79, 324, 713, 187, "#FFFFFF", 0.22], [0, 79, 540, 713, 187, "#B4DAD6", 0.75], [0, 79, 756, 713, 187, "#FFFFFF", 0.22],
    ...[0, 1, 2].flatMap((k) => [[k, 922, 324 + k * 216, 918, 187, "#FFFFFF", 0.35], [k, 922, 324 + k * 216, 22, 187, C[k], 0.42]])]) },
  s3: { size: PAGE, build(e) {
    const { T } = e; e.iso(4.9, [0, 10, 14]); e.plane(0.3);
    const p = e.G(715, 575), x = [-4.1, -1.35, 1.4, 4.1], y = 0.13, z = -1.5;
    e.box(11.2, 0.3, 6.4, "#E3F0EF", 0, -0.02, 0, 0.12, p); e.box(11.2, 0.1, 6.4, C[0], 0, -0.2, 0, 0.05, p);
    for (let k = 0; k < 4; k++) sheet(e, p, 1.4, 1.8, y + 0.06 + k * 0.16, { x: x[0] + k * 0.05, z, ln: k === 3 ? 5 : 0 });
    const ring = e.put(new T.Mesh(new T.TorusGeometry(0.62, 0.14, 20, 60), e.M("#3A4A66")), x[1] - 0.15, y + 0.2, z - 0.15, p); ring.rotation.x = -Math.PI / 2;
    e.cyl(0.56, 0.56, 0.05, e.M("#BFE0F2", { transparent: true, opacity: 0.6 }), x[1] - 0.15, y + 0.2, z - 0.15, p);
    e.cyl(0.13, 0.16, 1.1, "#D98200", x[1] + 0.68, y + 0.2, z + 0.68, p).rotation.set(Math.PI / 2, 0, -Math.PI / 4);
    e.box(1.7, 0.3, 1.7, INK, x[2], y + 0.15, z, 0.06, p); e.box(1.0, 0.16, 1.0, "#FFC233", x[2], y + 0.36, z, 0.05, p);
    for (let k = 0; k < 6; k++) for (const s of [-1, 1]) {
      e.box(0.1, 0.08, 0.26, "#B9C3CE", x[2] - 0.65 + k * 0.26, y + 0.06, z + s * 0.95, 0.02, p); e.box(0.26, 0.08, 0.1, "#B9C3CE", x[2] + s * 0.95, y + 0.06, z - 0.65 + k * 0.26, 0.02, p);
    }
    sheet(e, p, 1.4, 1.7, y + 0.1, { x: x[3], z, ln: 5 });
    x.forEach((v, k) => e.anchor(`t${k}`, p, v, 0.13, 0.35));
    e.grp(1); const o = e.G(1640, 545); e.box(3.0, 0.3, 3.0, "#F4DAD5", 0, 0, 0, 0.12, o); e.box(1.9, 1.3, 1.9, C[2], 0, 0.8, 0, 0.16, o);
    for (let k = 0; k < 4; k++) { const q = e.at(1352 + k * 36, 560); e.box(0.28, 0.08, 0.14, C[2], q.x, 0.05, q.z, 0.03); }
    e.grp(2); const d = new T.Group(); d.position.copy(p.position); e.put(d, p.position.x, p.position.y, p.position.z);
    e.box(10.4, 0.36, 1.15, C[0], 0, y + 0.18, 2.1, 0.12, d); e.anchor("det", d, 0, y + 0.36, 2.25);
  } },
  s4: { size: PAGE, build: slabs([
    ...[0, 1, 2].map((k) => [0, 79, 281 + k * 132, 374, 106, "#FFFFFF", 0.3]), [0, 640, 281, 600, 370, "#0B1222", 0.7],
    ...[0, 1, 2].map((k) => [0, 1426, 281 + k * 132, 414, 106, [C[0], "#B86E00", C[2]][k], 0.45])]) },
  s6: { size: PAGE, build(e) {
    e.iso(5, [5, 7.5, 16]); e.plane(0.3);
    const a = e.G(330, 560, 1.25); for (let k = 0; k < 6; k++) sheet(e, a, 2.4, 2.9, 0.06 + k * 0.13, { ln: k === 5 ? 6 : 0, hit: 3, c: k % 2 ? "#FFFFFF" : "#E4F0EF" });
    const b = e.G(1590, 560, 1.25); for (let k = 0; k < 2; k++) sheet(e, b, 2.4, 2.9, 0.06 + k * 0.13, { ln: k === 1 ? 3 : 0, c: "#FFF8EA" });
    const m = e.G(960, 570); e.box(2.5, 1.5, 1.9, INK, 0, 0.75, 0, 0.16, m); e.anchor("tok", m, 0, 0.78, 0.95);
    // two beams, as thick as their share of attention
    const bar = (x0, x1, w, c) => { const p = e.at(x0, 560), q = e.at(x1, 560); const g = new e.T.Group(); e.put(g, (p.x + q.x) / 2, 0, (p.z + q.z) / 2); g.rotation.y = -Math.atan2(q.z - p.z, q.x - p.x); e.box(p.distanceTo(q), 0.16, w, c, 0, 0.5, 0, 0.06, g); };
    bar(555, 830, 1.24, C[0]); bar(1105, 1375, 0.76, C[1]);
    e.grp(1); const y = 835, L = e.at(79, y), Rr = e.at(1841, y), len = L.distanceTo(Rr), g = new e.T.Group();
    e.put(g, L.x, 0, L.z); g.rotation.y = -Math.atan2(Rr.z - L.z, Rr.x - L.x);
    e.box(len * 0.62 - 0.04, 0.75, 0.9, C[0], len * 0.31, 0.38, 0, 0.12, g); e.box(len * 0.38 - 0.04, 0.75, 0.9, C[1], len * 0.81, 0.38, 0, 0.12, g);
    e.anchor("c0", g, len * 0.31, 0.38, 0.45); e.anchor("c1", g, len * 0.81, 0.38, 0.45);
  } },
  s7: { size: PAGE, build(e) {
    e.per(); e.plane(0.22, true, -1.2);
    [290, 905, 1520].forEach((px, i) => {
      e.grp(i); const g = new e.T.Group(); e.put(g, e.X(px), e.Y(590), 0); g.rotation.set(-0.1, 0.34, 0); g.scale.setScalar(0.88);
      e.box(4.3, 5.0, 0.14, "#FFFFFF", 0, 0, -0.1, 0.06, g); e.box(4.3, 0.1, 0.16, C[i], 0, 2.45, -0.1, 0.03, g);
      V[i].forEach((v, k) => {
        const z = 0.1 + v * 0.021, y = 1.72 - k * 1.15, on = v > 40;
        e.box(3.75, 1.0, 0.2, e.mix("#F0F3F5", on && i === 1 ? "#C27400" : C[i], on ? 1 : v > 20 ? 0.3 : 0.05), 0, y, z, 0.08, g);
        e.decal(3.7, 1.0, SENT[k], { s: 0.36, c: on ? "#fff" : INK, b: on ? 700 : 400, pad: 0.2 }, 0, y, z + 0.105, g);
        e.anchor(`v${i}${k}`, g, 2.25, y, z + 0.1);
      });
    });
  } },
  s8: { size: PAGE, build(e) { e.iso(4.6, [8, 7, 16]); e.plane(0.3); flow(e, [250, 745, 1270, 1690], 705, 1.05, 1); } },
  s9: { size: PAGE, build(e) { e.iso(6.1, [8, 6.2, 16]); e.plane(0.3); tank(e, "a", 520, 825, 28, "#E9B3AB", 26); e.grp(1); tank(e, "b", 1380, 825, 9, C[0], 8.4); } },
  s10: { size: PAGE, build(e) {
    e.iso(5.6, [8, 6.2, 16]); e.plane(0.3);
    [[7, C[0]], [36, BLUE], [21, VIOLET], [7, C[1]]].forEach(([n, c], i) => {
      const g = e.G(280 + i * 455, 690), h = 0.1;
      for (let k = 0; k < n; k++) {
        const o = e.box(2.1, 0.076, 2.5, k % 2 ? "#FFFFFF" : e.mix("#FFFFFF", c, 0.42), Math.sin(k * 2.1) * 0.05, 0.05 + k * h, Math.cos(k * 1.7) * 0.05, 0.02, g);
        o.rotation.y = Math.sin(k * 3.3) * 0.03;
      }
      e.box(2.1, 0.1, 2.5, c, 0, 0.06 + n * h, 0, 0.03, g); e.anchor(`t${i}`, g, 0, n * h + 0.1, 0);
    });
  } },
  s13: { size: PAGE, build(e) { e.iso(5, [0, 15, 8]); e.plane(0.3); [[88, C[0]], [33, "#5FA8A5"], [6, "#7C8797"]].forEach(([n, c], i) => board(e, [365, 960, 1555][i], 540, n, c, 0.98)); } },
  s14: { size: PAGE, build(e) { e.iso(4.8, [5, 9, 16]); e.plane(0.3); sheet(e, e.G(330, 430), 2.2, 2.7, 0.06, { ln: 6, hit: 3 }); e.grp(1); readings(e, 225, 103, 790, 1.5, 2.0); } },
  s15: { size: PAGE, build(e) {
    e.iso(5.4, [6, 6.8, 16]); e.plane(0.3);
    [[C[0], [8, 8, 60, 12, 12]], [C[1], [17, 20, 24, 20, 19]]].forEach(([c, vs], i) => {
      const g = e.G(270 + i * 520, 800); e.box(4.0, 0.22, 1.3, "#fff", 0, 0.11, 0, 0.08, g);
      vs.forEach((v, k) => { const h = v * 0.062; e.box(0.6, h, 0.6, k === 2 ? c : e.mix("#DCE4E8", c, 0.35), -1.48 + k * 0.74, 0.22 + h / 2, 0, 0.08, g); });
      e.anchor(`t${i}`, g, 0, vs[2] * 0.062 + 0.22, 0);
    });
    arrow(e, 530, 820);
  } },
  // ----------------------------------------------------------------------------------- poster
  p_sao: { size: [460, 330], build: coverStars({ x: 230, y: 165, s: 1.28 }) },
  p_kinh: { size: [460, 330], build: coverLens({ x: 236, y: 165, s: 1.15 }) },
  p_giay: { size: [480, 420], build(e) { e.per(); e.plane(0.0, true, -2.6); document3d(e, 245, 210, 1.22); } },
  p_cot: { size: [1874, 440], build(e) { e.iso(2.62, [6, 6.5, 16]); e.plane(0.3); columns(e, [330, 960, 1580], 345); } },
  p_quy: { size: [1160, 216], ext: 16, build(e) { e.iso(1.95, [8, 7, 16]); e.plane(0.3); flow(e, [135, 440, 765, 1035], 160, 0.84, 0); } },
  p_nho: { size: [680, 230], ext: 16, build(e) { e.iso(4.1, [8, 6.2, 16]); e.plane(0.3); tank(e, "a", 165, 190, 28, "#E9B3AB", 26); tank(e, "b", 500, 190, 9, C[0], 8.4); } },
  p_100: { size: [420, 300], build(e) { e.iso(2.9, [0, 15, 8]); e.plane(0.35); board(e, 210, 148, 88, "#FFC233", 1.12, "#FFFFFF", "#CFE3E2"); } },
  p_33: { size: [200, 145], build(e) { e.iso(2.9, [0, 15, 8]); e.plane(0.35); board(e, 100, 72, 33, "#FFC233", 1.12, "#FFFFFF", "#CFE3E2"); } },
  p_6: { size: [200, 145], build(e) { e.iso(2.9, [0, 15, 8]); e.plane(0.35); board(e, 100, 72, 6, "#FFC233", 1.12, "#FFFFFF", "#CFE3E2"); } },
  p_doc1: { size: [230, 130], build(e) { e.iso(1.7, [5, 9, 16]); e.plane(0.35); sheet(e, e.G(115, 68), 2.2, 2.7, 0.06, { ln: 6, hit: 3 }); } },
  p_doc11: { size: [480, 130], build(e) { e.iso(1.7, [5, 9, 16]); e.plane(0.35); readings(e, 62, 33, 85, 1.6, 2.1); } },
};
