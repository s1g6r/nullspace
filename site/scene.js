/* Live scenes.

   Five designed instruments, one visual language. Near-black space; amber is
   apparatus and what a design cannot recover, jade is signal and what it can,
   white is the measurement itself. All readings are synthetic.

   Construction rules, which are what separate an object from a primitive:
     - no raw boxes; every solid is an extruded rounded profile with a bevel,
       so edges catch light
     - materials are differentiated (anodised housing, rubber, machined metal,
       ceramic, emissive), not one grey everywhere
     - connections are tube curves with dots travelling along them
     - panels are live canvas textures drawing their own readout

   The inline SVG behind each canvas is a poster and stays until its scene is
   ready, so the page is complete without WebGL. Scenes build lazily and stop
   rendering when scrolled away. */
import * as THREE from './vendor/three.module.js';

const AM = '#f5a524', AM_HOT = '#ffd79a', JD = '#2dd4a7', JD_HOT = '#a8f2da', WH = '#f4f5f7';
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const TAU = Math.PI * 2;

/* ── materials ───────────────────────────────────────────────────── */

const mat = (color, metalness = 0.3, roughness = 0.45) =>
  new THREE.MeshStandardMaterial({ color, metalness, roughness });

const HOUSING = mat('#1b2432', 0.52, 0.34);   // anodised instrument body
const RUBBER  = mat('#0e141d', 0.05, 0.78);   // feet, grips
const STEEL   = mat('#aab7cb', 0.88, 0.21);   // posts, rails
const CERAMIC = mat('#c2ccda', 0.10, 0.46);   // slides, sensor faces
const BEZEL   = mat('#131a26', 0.42, 0.40);   // panel surrounds
const emissive = (color, i = 1.1) => new THREE.MeshStandardMaterial({
  color, emissive: color, emissiveIntensity: i, metalness: 0.2, roughness: 0.3 });
const glowMat = color => new THREE.MeshBasicMaterial({ color, toneMapped: false });

/* ── geometry helpers ────────────────────────────────────────────── */

function roundedShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  r = Math.min(r, w / 2 - 0.001, h / 2 - 0.001);
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

/** a box with rounded corners AND a bevel, so every edge picks up a highlight */
function roundedBox(w, h, d, r = 0.08) {
  const bevel = Math.min(0.022, d / 4, w / 6, h / 6);
  const g = new THREE.ExtrudeGeometry(roundedShape(w - bevel * 2, h - bevel * 2, r), {
    depth: d - bevel * 2, bevelEnabled: true, bevelSegments: 3,
    bevelSize: bevel, bevelThickness: bevel, steps: 1, curveSegments: 12 });
  g.translate(0, 0, -d / 2 + bevel);
  return g;
}

/** the same, lying flat: w across, d deep, h tall */
function slab(w, d, h, r = 0.08) {
  const g = roundedBox(w, d, h, r);
  g.rotateX(-Math.PI / 2);
  return g;
}

function put(parent, geo, material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}

function feet(parent, w, d, y) {
  const g = new THREE.CylinderGeometry(0.09, 0.1, 0.1, 12);
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) =>
    put(parent, g, RUBBER, a * w, y, b * d));
}

/** a cable as a real tube, plus a travelling-dot driver */
function cable(parent, pts, color = '#2f3e59', width = 0.028) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  put(parent, new THREE.TubeGeometry(c, 44, width, 6, false),
    new THREE.MeshStandardMaterial({ color, metalness: 0.3, roughness: 0.6 }));
  return c;
}

function travellers(parent, curve, n, color = JD_HOT, speed = 0.17, r = 0.036) {
  const dots = [];
  for (let i = 0; i < n; i++) dots.push(put(parent, new THREE.SphereGeometry(r, 10, 8), glowMat(color)));
  return t => dots.forEach((d, i) => {
    const u = (t * speed + i / n) % 1;
    d.position.copy(curve.getPoint(u));
    d.scale.setScalar(0.6 + Math.sin(u * Math.PI) * 0.7);
  });
}

/** a flat panel whose face is a canvas we redraw every frame */
function panel(parent, w, h, draw, r = 0.06) {
  const g = new THREE.Group();
  put(g, roundedBox(w + 0.16, h + 0.16, 0.09, r + 0.03), BEZEL);
  const canvas = document.createElement('canvas');
  canvas.width = 512; canvas.height = Math.round(512 * h / w);
  const ctx = canvas.getContext('2d');
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.ShapeGeometry(roundedShape(w, h, r));
  const pos = face.attributes.position, uv = face.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5);
  put(g, face, new THREE.MeshBasicMaterial({ map: tex, toneMapped: false })).position.z = 0.047;
  parent.add(g);
  return { group: g, tick: t => { draw(ctx, canvas.width, canvas.height, t); tex.needsUpdate = true; } };
}

function softSprite(color, size, opacity) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, color); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true,
      opacity, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  m.userData.noFit = true;
  return m;
}

/* ── screen readouts ─────────────────────────────────────────────── */

/** a positional heat field with a scan line crossing it */
function fieldReadout(ctx, W, H, t) {
  ctx.fillStyle = '#060b14'; ctx.fillRect(0, 0, W, H);
  const cols = 24, rows = 16, pw = (W - 48) / cols, ph = (H - 86) / rows;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const u = c / (cols - 1), v = r / (rows - 1);
    const edge = Math.min(u, v, 1 - u, 1 - v) * 2;
    const a = Math.pow(1 - edge, 1.8) * (0.72 + Math.sin(t * 0.9 + u * 5) * 0.12);
    ctx.fillStyle = `rgba(245,165,36,${(0.05 + a * 0.85).toFixed(3)})`;
    ctx.fillRect(24 + c * pw, 60 + r * ph, pw - 1.5, ph - 1.5);
  }
  const sx = 24 + ((t * 0.22) % 1) * (W - 48);
  const g = ctx.createLinearGradient(sx - 16, 0, sx + 16, 0);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,.5)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(sx - 16, 60, 32, H - 86);
  ctx.fillStyle = '#8aa0c4'; ctx.font = '600 20px ui-monospace, monospace';
  ctx.fillText('POSITIONAL FIELD', 24, 36);
  ctx.fillStyle = AM;
  ctx.fillText((0.74 + Math.sin(t * 0.7) * 0.06).toFixed(2) + ' SD', W - 118, 36);
}

/** two bars: the part inside the subspace, and the part that survives */
function splitReadout(ctx, W, H, t) {
  ctx.fillStyle = '#060b14'; ctx.fillRect(0, 0, W, H);
  const a = 0.62 + Math.sin(t * 0.6) * 0.07;
  const bars = [['ALIASED', a, AM], ['RECOVERABLE', 1 - a, JD]];
  ctx.font = '600 19px ui-monospace, monospace';
  bars.forEach(([label, frac, col], i) => {
    const y = 48 + i * 74;
    ctx.fillStyle = '#7f93b5'; ctx.fillText(label, 26, y - 10);
    ctx.fillStyle = 'rgba(255,255,255,.07)'; ctx.fillRect(26, y, W - 52, 26);
    ctx.fillStyle = col; ctx.fillRect(26, y, (W - 52) * frac, 26);
    ctx.fillStyle = col; ctx.fillText(frac.toFixed(2), W - 86, y + 46);
  });
}

/** a tally of what the gate admitted and turned away */
function gateReadout(ctx, W, H, t) {
  ctx.fillStyle = '#060b14'; ctx.fillRect(0, 0, W, H);
  ctx.font = '600 22px ui-monospace, monospace';
  ctx.fillStyle = '#7f93b5'; ctx.fillText('GATE', 24, 40);
  const pass = 180 + Math.floor(t * 1.7), drop = 44 + Math.floor(t * 0.42);
  ctx.font = '600 44px ui-monospace, monospace';
  ctx.fillStyle = JD_HOT; ctx.fillText(String(pass), 24, 100);
  ctx.fillStyle = AM; ctx.fillText(String(drop), 24, 156);
  ctx.font = '600 18px ui-monospace, monospace';
  ctx.fillStyle = '#5f7399';
  ctx.fillText('admitted', 150, 100); ctx.fillText('turned away', 120, 156);
}

/* ── the five instruments ────────────────────────────────────────── */

const BUILD = {

  /* 1. The imaging bench. A specimen on a stage, an optic above it, and the
        screen the reading lands on — where the artifact is born. */
  hero(root) {
    const rig = new THREE.Group(); root.add(rig);

    put(rig, slab(7.6, 4.6, 0.42, 0.18), HOUSING, 0, -0.21, 0);
    feet(rig, 3.4, 1.9, -0.46);
    put(rig, slab(6.4, 3.6, 0.07, 0.1), mat('#121a26', 0.3, 0.6), 0, 0.03, 0);

    // column and cantilevered optic
    put(rig, roundedBox(0.4, 4.3, 0.4, 0.12), STEEL, -2.5, 2.1, -1.5).rotation.x = 0;
    put(rig, roundedBox(0.52, 0.3, 0.52, 0.1), CERAMIC, -2.5, 3.5, -1.5);
    const head = new THREE.Group(); head.position.set(-0.9, 3.46, 0.45); rig.add(head);
    put(head, slab(2.6, 1.7, 0.72, 0.16), HOUSING, 0, 0, 0);
    put(head, roundedBox(1.9, 0.9, 0.2, 0.08), STEEL, -1.0, 0, 0.95).rotation.y = Math.PI / 2;
    const lensRing = put(head, new THREE.TorusGeometry(0.42, 0.07, 10, 36), CERAMIC, 0.5, -0.38, 0);
    lensRing.rotation.x = Math.PI / 2;
    const lens = put(head, new THREE.CircleGeometry(0.38, 28), emissive(AM_HOT, 2.2), 0.5, -0.4, 0);
    lens.rotation.x = -Math.PI / 2;

    // light cone onto the stage
    const cone = put(rig, new THREE.ConeGeometry(1.5, 3.0, 36, 1, true),
      new THREE.MeshBasicMaterial({ color: AM_HOT, transparent: true, opacity: 0.15,
        side: THREE.BackSide, depthWrite: false,
        blending: THREE.AdditiveBlending }),
      -0.4, 1.56, 0.45);
    cone.userData.noFit = true;

    // the specimen: a ceramic slide with a warm band where the edge artifact sits
    const slide = put(rig, slab(3.0, 2.1, 0.09, 0.08), CERAMIC, -0.4, 0.11, 0.45);
    const band = put(rig, slab(2.84, 0.42, 0.015, 0.02), emissive(AM, 0.85), -0.4, 0.17, 0.45);
    const wash = softSprite(AM, 3.4, 0.24); wash.rotation.x = -Math.PI / 2;
    wash.position.set(-0.4, 0.22, 0.45); rig.add(wash);

    // the screen the reading lands on
    const screenG = new THREE.Group();
    screenG.position.set(2.45, 2.05, -1.5);
    screenG.rotation.y = 0.5;
    rig.add(screenG);
    put(screenG, roundedBox(0.24, 1.0, 0.24, 0.08), STEEL, 0, -1.72, -0.12);
    put(screenG, slab(1.4, 0.9, 0.12, 0.1), HOUSING, 0, -2.2, -0.12);
    const screen = panel(screenG, 3.2, 2.25, fieldReadout, 0.1);

    const run = cable(rig, [[0.1, 3.2, 0.6], [1.3, 3.1, -0.2], [2.1, 2.7, -1.0], [2.3, 2.3, -1.4]]);
    const runDots = travellers(rig, run, 3, AM_HOT, 0.21);

    return { camera: [8.5, 5.6, 11], target: [0, 1.5, 0], fill: 0.95, tick(t) {
      screen.tick(t);
      runDots(t);
      lens.material.emissiveIntensity = 1.3 + Math.sin(t * 1.7) * 0.35;
      band.position.x = -0.4 + Math.sin(t * 0.5) * 0.02;
      band.material.emissiveIntensity = 0.8 + Math.sin(t * 1.2) * 0.2;
      cone.material.opacity = 0.11 + Math.sin(t * 1.7) * 0.025;
    } };
  },

  /* 2. A rack of samples: many produced, a few ever checked. */
  story(root) {
    const rig = new THREE.Group(); root.add(rig);
    const COLS = 24, ROWS = 5, SP = 0.6;
    const W = (COLS - 1) * SP, D = (ROWS - 1) * SP;

    put(rig, slab(W + 1.5, D + 1.4, 0.52, 0.2), HOUSING, 0, -0.26, 0);
    feet(rig, W / 2 - 0.3, D / 2 - 0.2, -0.54);
    put(rig, slab(W + 0.9, D + 0.85, 0.09, 0.12), mat('#131b28', 0.35, 0.6), 0, 0.03, 0);

    const N = COLS * ROWS;
    const tube = new THREE.InstancedMesh(
      new THREE.CylinderGeometry(0.17, 0.17, 1.1, 16, 1, true),
      new THREE.MeshStandardMaterial({ color: '#9fb0c9', metalness: 0.22, roughness: 0.18,
        transparent: true, opacity: 0.42, side: THREE.DoubleSide }), N);
    const collar = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.195, 0.195, 0.1, 16), STEEL, N);
    const fill = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.14, 0.14, 0.5, 14),
      new THREE.MeshBasicMaterial({ toneMapped: false }), N);
    fill.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
    rig.add(tube, collar, fill);

    const d = new THREE.Object3D();
    const checked = [], cA = new THREE.Color('#8a5a12'), cJ = new THREE.Color(JD_HOT);
    const cols = fill.instanceColor.array;
    let seed = 19;
    const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
    for (let i = 0; i < N; i++) {
      const c = i % COLS, r = (i / COLS) | 0;
      const x = -W / 2 + c * SP, z = -D / 2 + r * SP;
      d.rotation.set(0, 0, 0); d.scale.setScalar(1);
      d.position.set(x, 0.62, z); d.updateMatrix(); tube.setMatrixAt(i, d.matrix);
      d.position.set(x, 1.14, z); d.updateMatrix(); collar.setMatrixAt(i, d.matrix);
      d.position.set(x, 0.36, z); d.updateMatrix(); fill.setMatrixAt(i, d.matrix);
      const ok = rnd() < 0.075;
      if (ok) checked.push({ i, x, z });
      const col = ok ? cJ : cA;
      cols[i * 3] = col.r; cols[i * 3 + 1] = col.g; cols[i * 3 + 2] = col.b;
    }
    [tube, collar, fill].forEach(m => { m.instanceMatrix.needsUpdate = true; });
    fill.instanceColor.needsUpdate = true;

    checked.forEach(c => {
      const g = softSprite(JD, 1.5, 0.5);
      g.position.set(c.x, 0.75, c.z); rig.add(g);
    });
    const wash = softSprite(AM, W * 0.8, 0.2); wash.rotation.x = -Math.PI / 2;
    wash.position.y = 0.16; rig.add(wash);

    return { camera: [3.0, 6.4, 11.5], target: [0, 0.5, 0], fill: 0.94, tick(t) {
      // a reader passes along the rack, lifting each tube it reaches
      const head = ((t * 0.09) % 1) * (W + 2) - (W / 2 + 1);
      for (let i = 0; i < N; i++) {
        const c = i % COLS, r = (i / COLS) | 0;
        const x = -W / 2 + c * SP, z = -D / 2 + r * SP;
        const near = Math.max(0, 1 - Math.abs(x - head) / 1.3);
        const isOk = cols[i * 3 + 1] > 0.5;
        const k = isOk ? 1 : 0.34 + near * 0.5;
        const base = isOk ? cJ : cA;
        cols[i * 3] = base.r * k; cols[i * 3 + 1] = base.g * k; cols[i * 3 + 2] = base.b * k;
        d.rotation.set(0, 0, 0);
        d.scale.set(1, 1 + (isOk ? Math.sin(t * 1.6 + i) * 0.04 : 0), 1);
        d.position.set(x, 0.36 + near * 0.03, z); d.updateMatrix(); fill.setMatrixAt(i, d.matrix);
      }
      fill.instanceColor.needsUpdate = true;
      fill.instanceMatrix.needsUpdate = true;
    } };
  },

  /* 3. A specimen, and the measurement that casts a shadow into the subspace
        the design cannot see past. */
  alias(root) {
    const rig = new THREE.Group(); root.add(rig);

    put(rig, slab(5.4, 4.0, 0.36, 0.16), HOUSING, 0, -0.18, 0);
    feet(rig, 2.3, 1.6, -0.4);
    const deck = put(rig, slab(4.5, 3.2, 0.06, 0.1), CERAMIC, 0, 0.03, 0);

    // the grid etched on the deck: the nuisance subspace, drawn on a real surface
    const pts = [];
    for (let i = 0; i <= 9; i++) { const x = -2.1 + (i / 9) * 4.2; pts.push(x, 0.07, -1.45, x, 0.07, 1.45); }
    for (let j = 0; j <= 6; j++) { const z = -1.45 + (j / 6) * 2.9; pts.push(-2.1, 0.07, z, 2.1, 0.07, z); }
    rig.add(new THREE.LineSegments(
      new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)),
      new THREE.LineBasicMaterial({ color: AM, transparent: true, opacity: 0.34 })));

    const O = new THREE.Vector3(-1.5, 0.08, 0.9);
    const TIP = new THREE.Vector3(0.95, 3.1, -0.55);
    const SH = new THREE.Vector3(TIP.x, 0.1, TIP.z);

    // the measurement: a machined post with a lit head
    const v = TIP.clone().sub(O), len = v.length();
    const post = put(rig, new THREE.CylinderGeometry(0.055, 0.055, len, 12), STEEL);
    post.position.copy(O).addScaledVector(v, 0.5);
    post.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize());
    const headBall = put(rig, new THREE.SphereGeometry(0.17, 20, 16), glowMat(WH));
    headBall.position.copy(TIP);
    rig.add(softSprite(WH, 1.9, 0.5).translateX(TIP.x).translateY(TIP.y).translateZ(TIP.z));

    // the aliased part, lying in the subspace
    const sv = SH.clone().sub(O), sl = sv.length();
    const bar = put(rig, roundedBox(sl, 0.13, 0.13, 0.05), emissive(AM, 2.0));
    bar.position.copy(O).addScaledVector(sv, 0.5); bar.position.y = 0.14;
    bar.rotation.y = -Math.atan2(sv.z, sv.x);

    // what survives
    const rv = TIP.clone().sub(SH), rl = rv.length();
    const res = put(rig, new THREE.CylinderGeometry(0.05, 0.05, rl, 10), emissive(JD, 1.6));
    res.position.copy(SH).addScaledVector(rv, 0.5);
    res.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), rv.clone().normalize());

    const rings = [0, 1, 2].map(() => {
      const r = put(rig, new THREE.RingGeometry(0.3, 0.345, 54),
        new THREE.MeshBasicMaterial({ color: AM_HOT, transparent: true,
          side: THREE.DoubleSide, depthWrite: false, toneMapped: false }), SH.x, 0.09, SH.z);
      r.rotation.x = -Math.PI / 2; r.userData.noFit = true; return r;
    });

    const scr = new THREE.Group();
    scr.position.set(-2.25, 1.35, 0.55); scr.rotation.set(-0.06, 0.72, 0);
    rig.add(scr);
    put(scr, roundedBox(0.18, 0.9, 0.18, 0.06), STEEL, 0, -1.05, -0.1);
    put(scr, slab(1.0, 0.7, 0.12, 0.08), HOUSING, 0, -1.48, -0.1);
    const screen = panel(scr, 2.2, 1.25, splitReadout, 0.07);

    return { camera: [6.6, 5.4, 8.4], target: [0, 1.1, 0], fill: 0.92, tick(t) {
      screen.tick(t);
      rings.forEach((r, k) => {
        const u = (t * 0.3 + k / 3) % 1;
        r.scale.setScalar(0.6 + u * 4.4);
        r.material.opacity = 0.5 * (1 - u);
      });
      headBall.scale.setScalar(1 + Math.sin(t * 2.0) * 0.09);
      bar.material.emissiveIntensity = 1.7 + Math.sin(t * 1.3) * 0.4;
    } };
  },

  /* 4. A sensor array, and the field the instrument lays over everything it
        reads. */
  field(root) {
    const rig = new THREE.Group(); root.add(rig);

    put(rig, slab(6.0, 4.3, 0.44, 0.18), HOUSING, 0, -0.22, 0);
    feet(rig, 2.6, 1.75, -0.48);
    put(rig, slab(5.0, 3.4, 0.07, 0.1), mat('#101723', 0.3, 0.62), 0, 0.03, 0);

    // recessed ceramic sensor pads
    const nx = 14, nz = 9;
    const pads = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.11, 0.11, 0.05, 14),
      CERAMIC, nx * nz);
    const d = new THREE.Object3D();
    let i = 0;
    for (let a = 0; a < nx; a++) for (let b = 0; b < nz; b++, i++) {
      d.position.set(-2.3 + (a / (nx - 1)) * 4.6, 0.07, -1.5 + (b / (nz - 1)) * 3.0);
      d.updateMatrix(); pads.setMatrixAt(i, d.matrix);
    }
    pads.instanceMatrix.needsUpdate = true; rig.add(pads);

    // the field itself, hovering over the array
    const geo = new THREE.PlaneGeometry(5.0, 3.4, 40, 26);
    const base = geo.attributes.position.array.slice();
    const surf = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
      color: AM, emissive: AM, emissiveIntensity: 0.34, transparent: true, opacity: 0.2,
      side: THREE.DoubleSide, depthWrite: false, roughness: 0.4 }));
    const wire = new THREE.LineSegments(new THREE.WireframeGeometry(geo),
      new THREE.LineBasicMaterial({ color: '#b3c0db', transparent: true, opacity: 0.32 }));
    const sheet = new THREE.Group(); sheet.add(surf, wire);
    sheet.rotation.x = -Math.PI / 2; sheet.position.y = 1.5; rig.add(sheet);

    const hgt = (x, z) => {
      const u = x / 5 + 0.5, v = z / 3.4 + 0.5;
      return Math.pow(1 - Math.min(u, v, 1 - u, 1 - v) * 2, 1.8) * 1.25;
    };
    const probes = [[-1.7, -1.0], [0.3, 0.2], [1.6, -0.7]].map(([x, z]) => {
      const c = cable(rig, [[x, 0.1, z], [x, 0.9, z], [x, 1.5 + hgt(x, z), z]], '#24405e', 0.022);
      const dot = put(rig, new THREE.SphereGeometry(0.1, 12, 10), glowMat(JD_HOT));
      return { dot, x, z, run: travellers(rig, c, 2, JD_HOT, 0.3, 0.03) };
    });

    const scr = new THREE.Group();
    scr.position.set(3.15, 1.75, -1.35); scr.rotation.y = 0.5; rig.add(scr);
    put(scr, roundedBox(0.2, 0.95, 0.2, 0.07), STEEL, 0, -1.3, -0.1);
    put(scr, slab(1.1, 0.75, 0.12, 0.08), HOUSING, 0, -1.78, -0.1);
    const screen = panel(scr, 2.3, 1.6, fieldReadout, 0.08);

    const wash = softSprite(AM, 7, 0.3); wash.rotation.x = -Math.PI / 2;
    wash.position.y = 1.1; rig.add(wash);

    return { camera: [7.2, 5.6, 8.8], target: [0, 1.0, 0], fill: 0.92, tick(t) {
      screen.tick(t);
      const a = geo.attributes.position;
      for (let k = 0; k < a.count; k++) {
        const u = base[k * 3] / 5 + 0.5, vv = base[k * 3 + 1] / 3.4 + 0.5;
        const e = Math.min(u, vv, 1 - u, 1 - vv) * 2;
        a.setZ(k, Math.pow(1 - e, 1.8) * 1.25 * (1 + Math.sin(t * 0.85 + u * 5) * 0.1));
      }
      a.needsUpdate = true; geo.computeVertexNormals();
      probes.forEach((p, k) => {
        p.dot.position.set(p.x, 1.5 + hgt(p.x, p.z) + 0.06, p.z);
        p.dot.scale.setScalar(1 + Math.sin(t * 1.5 + k) * 0.17);
        p.run(t);
      });
    } };
  },

  /* 5. A carrier loop, and the gate deciding what re-enters the campaign. */
  loop(root) {
    const rig = new THREE.Group(); root.add(rig);
    const R = 3.3;

    put(rig, new THREE.TorusGeometry(R, 0.055, 10, 150), STEEL).rotation.x = Math.PI / 2;
    put(rig, new THREE.TorusGeometry(R, 0.016, 8, 150),
      new THREE.MeshBasicMaterial({ color: '#2f3e59' })).rotation.x = Math.PI / 2;

    const N = 34, GATE = -Math.PI / 2;
    const puck = new THREE.InstancedMesh(roundedBox(0.34, 0.34, 0.16, 0.07),
      mat('#263146', 0.5, 0.4), N);
    const cap = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 12),
      glowMat(JD_HOT), N);
    cap.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
    rig.add(puck, cap);

    // gate: an arch straddling the rail with a lit aperture
    const gate = new THREE.Group();
    gate.position.set(R * Math.cos(GATE), 0, R * Math.sin(GATE));
    gate.lookAt(0, 0, 0);
    rig.add(gate);
    put(gate, roundedBox(1.5, 0.22, 0.5, 0.08), HOUSING, 0, 0.92, 0);
    [-1, 1].forEach(s => put(gate, roundedBox(0.22, 1.9, 0.5, 0.08), HOUSING, s * 0.64, 0.0, 0));
    put(gate, slab(1.9, 0.7, 0.14, 0.07), HOUSING, 0, -0.92, 0);
    const aperture = put(gate, new THREE.TorusGeometry(0.46, 0.045, 10, 40), emissive(AM, 2.2), 0, 0.05, 0);
    const spark = softSprite(AM, 2.6, 0.55); spark.position.set(0, 0.05, 0.1); gate.add(spark);
    const scr = new THREE.Group(); scr.position.set(0, 0.92, 0.33); scr.rotation.x = -0.1;
    gate.add(scr);
    const screen = panel(scr, 1.25, 0.52, gateReadout, 0.05);

    const d = new THREE.Object3D();
    const rejected = new Array(N).fill(0).map((_, i) => i % 5 === 2);
    const cJ = new THREE.Color(JD_HOT), cA = new THREE.Color(AM);
    const colors = cap.instanceColor.array;
    const gateA = ((GATE % TAU) + TAU) % TAU;

    return { camera: [5.6, 5.4, 7.6], target: [0, 0.3, 0], fill: 0.92, tick(t) {
      screen.tick(t);
      for (let i = 0; i < N; i++) {
        let a = ((i / N) * TAU + t * 0.21) % TAU;
        let past = a - gateA; if (past < 0) past += TAU;
        const out = rejected[i] && past < 1.4 ? past * 1.7 : 0;
        const rr = R + out, fade = out ? Math.max(0, 1 - out / 2.3) : 1;
        const x = rr * Math.cos(a), z = rr * Math.sin(a), y = out * 0.3;
        d.position.set(x, y + 0.14, z);
        d.rotation.set(0, -a, 0);
        d.scale.setScalar(0.6 + fade * 0.4);
        d.updateMatrix(); puck.setMatrixAt(i, d.matrix);
        d.position.y = y + 0.25; d.updateMatrix(); cap.setMatrixAt(i, d.matrix);
        const c = rejected[i] ? cA : cJ;
        colors[i * 3] = c.r * fade; colors[i * 3 + 1] = c.g * fade; colors[i * 3 + 2] = c.b * fade;
      }
      puck.instanceMatrix.needsUpdate = true;
      cap.instanceMatrix.needsUpdate = true;
      cap.instanceColor.needsUpdate = true;
      aperture.material.emissiveIntensity = 1.9 + Math.sin(t * 2.1) * 0.6;
    } };
  }
};

/* ── mounting ────────────────────────────────────────────────────── */

function mount(host) {
  const name = host.dataset.scene;
  if (!BUILD[name]) return;
  const canvas = host.querySelector('canvas');
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true,
      powerPreference: 'high-performance' });
  } catch (e) { return; }
  if (!renderer.getContext()) return;

  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;

  const scene = new THREE.Scene();
  const root = new THREE.Group();
  root.rotation.y = -0.24;
  scene.add(root);
  scene.add(new THREE.AmbientLight(0x8fa0c4, 0.85));
  scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x0a0e16, 1.0));
  const key = new THREE.DirectionalLight(0xeaf1ff, 2.3); key.position.set(-7, 12, 8); scene.add(key);
  const rim = new THREE.DirectionalLight(0x86a0d8, 1.5); rim.position.set(8, 3.5, -9); scene.add(rim);
  const warm = new THREE.PointLight(0xffc46b, 18, 22, 2); warm.position.set(0, 2.4, 1.6); scene.add(warm);

  const spec = BUILD[name](root);
  const camera = new THREE.PerspectiveCamera(33, 1, 0.1, 400);
  const home = new THREE.Vector3(...spec.camera);
  const target = new THREE.Vector3(...(spec.target || [0, 0, 0]));
  const dir = home.clone().sub(target).normalize();
  const fill = spec.fill || 0.92;
  const corners = Array.from({ length: 8 }, () => new THREE.Vector3());
  const lb = new THREE.Box3(), gBox = new THREE.Box3();
  const mInv = new THREE.Matrix4(), mTmp = new THREE.Matrix4(), mid = new THREE.Vector3();

  /* Fit the subject's ORIENTED box. A world-axis box around a rotated scene is
     much larger than the scene, and fitting it leaves everything small. */
  function localBounds(obj) {
    obj.updateWorldMatrix(true, true);
    mInv.copy(obj.matrixWorld).invert();
    lb.makeEmpty();
    obj.traverse(o => {
      if (!o.geometry || o.userData.noFit) return;
      /* An InstancedMesh's geometry box is the UNIT shape, not where the
         instances actually are, so a scene built from instances would fit to
         one cylinder and zoom to nothing. computeBoundingBox() on the mesh
         walks the instance matrices. */
      if (o.isInstancedMesh) {
        if (!o.boundingBox) o.computeBoundingBox();
        gBox.copy(o.boundingBox);
      } else {
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        gBox.copy(o.geometry.boundingBox);
      }
      gBox.applyMatrix4(mTmp.multiplyMatrices(mInv, o.matrixWorld));
      lb.union(gBox);
    });
    return lb;
  }

  function reframe() {
    const subject = spec.fit || root;
    const b = localBounds(subject);
    if (b.isEmpty()) return;
    for (let i = 0; i < 8; i++) corners[i]
      .set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z)
      .applyMatrix4(subject.matrixWorld);
    mid.set(0, 0, 0);
    for (const c of corners) mid.add(c);
    mid.multiplyScalar(1 / 8);
    let dist = corners.reduce((m, c) => Math.max(m, c.distanceTo(mid)), 0) * 2.2;
    for (let it = 0; it < 5; it++) {
      camera.position.copy(mid).addScaledVector(dir, dist);
      camera.lookAt(mid);
      camera.updateMatrixWorld(true);
      camera.updateProjectionMatrix();
      let m = 0;
      for (const c of corners) {
        const v = c.clone().project(camera);
        m = Math.max(m, Math.abs(v.x), Math.abs(v.y));
      }
      if (!isFinite(m) || m <= 0) break;
      dist *= m / fill;
    }
    target.copy(mid);
    home.copy(mid).addScaledVector(dir, dist);
  }

  function size() {
    const r = host.getBoundingClientRect();
    if (!r.width || !r.height) return;
    renderer.setSize(r.width, r.height, false);
    camera.aspect = r.width / r.height;
    camera.updateProjectionMatrix();
    reframe();
  }
  size();
  addEventListener('resize', size);

  let px = 0, py = 0, tx = 0, ty = 0;
  if (!REDUCED) host.addEventListener('pointermove', e => {
    const r = host.getBoundingClientRect();
    tx = ((e.clientX - r.left) / r.width - 0.5) * 2;
    ty = ((e.clientY - r.top) / r.height - 0.5) * 2;
  });
  host.addEventListener('pointerleave', () => { tx = ty = 0; });

  const clock = new THREE.Clock();
  let running = false, raf = 0;

  function loop() {
    const t = clock.getElapsedTime();
    px += (tx - px) * 0.05; py += (ty - py) * 0.05;
    camera.position.set(home.x + px * 1.9, home.y - py * 1.4, home.z);
    camera.lookAt(target);
    if (!REDUCED) {
      root.rotation.y = -0.24 + Math.sin(t * 0.14) * 0.055;
      spec.tick && spec.tick(t);
    }
    renderer.render(scene, camera);
    if (running) raf = requestAnimationFrame(loop);
  }

  function start() { if (running) return; running = true; clock.start(); loop(); }
  function stop() { running = false; cancelAnimationFrame(raf); }

  spec.tick && spec.tick(0);
  renderer.render(scene, camera);
  host.classList.add('scene-ready');
  if (REDUCED) return;
  new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? start() : stop()),
    { rootMargin: '150px' }).observe(host);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
}

const io = new IntersectionObserver((es, obs) => {
  es.forEach(e => { if (e.isIntersecting) { obs.unobserve(e.target); mount(e.target); } });
}, { rootMargin: '400px' });
document.querySelectorAll('[data-scene]').forEach(h => io.observe(h));
