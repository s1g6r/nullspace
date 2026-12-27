/* Live scenes.

   Five different subjects, one visual language — near-black space, amber for
   apparatus and what a design cannot recover, jade for signal and what it can,
   white for the measurement itself. The inline SVG behind each canvas is a
   poster and stays visible until its scene is ready, so the page is complete
   without WebGL. Scenes build lazily and stop rendering when scrolled away. */
import * as THREE from './vendor/three.module.js';

const AM = 0xf5a524, AM_HOT = 0xffd79a, JD = 0x2dd4a7, JD_HOT = 0xa8f2da, WH = 0xf4f5f7;
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const TAU = Math.PI * 2;

/* ── shared pieces ───────────────────────────────────────────────── */

function softSprite(color, size, opacity) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, '#' + color.toString(16).padStart(6, '0'));
  g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true,
      opacity, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  m.userData.noFit = true;
  return m;
}

/** a glowing arrow from a to b */
function arrow(a, b, color, r = 0.055) {
  const g = new THREE.Group();
  const dir = b.clone().sub(a), len = dir.length();
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(r, r, Math.max(0.01, len - 0.42), 10),
    new THREE.MeshBasicMaterial({ color, toneMapped: false }));
  const head = new THREE.Mesh(new THREE.ConeGeometry(r * 3.1, 0.42, 14),
    new THREE.MeshBasicMaterial({ color, toneMapped: false }));
  shaft.position.y = (len - 0.42) / 2; head.position.y = len - 0.21;
  g.add(shaft, head);
  g.position.copy(a);
  g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  return g;
}

/** translucent subspace with a grid drawn on it */
function subspace(w, h, color = AM) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.07,
      side: THREE.DoubleSide, depthWrite: false })));
  const pts = [], N = 10, M = 7;
  for (let i = 0; i <= N; i++) { const x = -w / 2 + (i / N) * w; pts.push(x, -h / 2, 0, x, h / 2, 0); }
  for (let j = 0; j <= M; j++) { const y = -h / 2 + (j / M) * h; pts.push(-w / 2, y, 0, w / 2, y, 0); }
  g.add(new THREE.LineSegments(
    new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)),
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.26 })));
  g.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(w, h)),
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.6 })));
  return g;
}

/** a drifting cloud of measurement points */
function pointField(nx, ny, nz, span, opts = {}) {
  const n = nx * ny * nz;
  const mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(opts.r || 0.055, 7, 6),
    new THREE.MeshBasicMaterial({ color: opts.color || 0x7f8cab, toneMapped: false }), n);
  const d = new THREE.Object3D(), home = [];
  let i = 0;
  for (let a = 0; a < nx; a++) for (let b = 0; b < ny; b++) for (let c = 0; c < nz; c++, i++) {
    const p = new THREE.Vector3(
      nx > 1 ? (a / (nx - 1) - 0.5) * span.x : 0,
      ny > 1 ? (b / (ny - 1) - 0.5) * span.y : 0,
      nz > 1 ? (c / (nz - 1) - 0.5) * span.z : 0);
    home.push(p);
    d.position.copy(p); d.updateMatrix(); mesh.setMatrixAt(i, d.matrix);
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.userData.home = home; mesh.userData.d = d;
  return mesh;
}

function driftField(mesh, t, amp = 0.12, rate = 0.5) {
  const { home, d } = mesh.userData;
  for (let i = 0; i < home.length; i++) {
    const p = home[i];
    d.position.set(p.x, p.y + Math.sin(t * rate + p.x * 0.6 + p.z * 0.4) * amp, p.z);
    d.updateMatrix(); mesh.setMatrixAt(i, d.matrix);
  }
  mesh.instanceMatrix.needsUpdate = true;
}

/* ── the five scenes ─────────────────────────────────────────────── */

const BUILD = {

  /* 1. The thesis: a subspace inside a field of measurements. Directions that
        clear it are recoverable; directions lying inside it are not. */
  hero(root) {
    const field = pointField(17, 5, 8, { x: 19, y: 4.4, z: 8.4 }, { color: 0x6c7a99, r: 0.052 });
    root.add(field);

    const plane = subspace(15, 7.4, AM);
    plane.rotation.set(-Math.PI / 2 + 0.26, 0, 0.12);
    plane.position.y = -0.4;
    root.add(plane);
    const wash = softSprite(AM, 22, 0.3); wash.rotation.x = -Math.PI / 2; wash.position.y = -0.55;
    root.add(wash);

    const O = new THREE.Vector3(-1.2, -0.2, 0);
    const free = [new THREE.Vector3(2.0, 3.3, -1.1), new THREE.Vector3(3.6, 2.5, 1.4)]
      .map(v => { const a = arrow(O, v, JD_HOT, 0.06); root.add(a); return a; });
    const lost = [new THREE.Vector3(3.9, -1.0, -2.2), new THREE.Vector3(1.4, -1.3, 2.6)]
      .map(v => {
        const a = arrow(O, v, AM, 0.05);
        a.children.forEach(c => { c.material = c.material.clone(); c.material.transparent = true; });
        root.add(a); return a;
      });
    const hub = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16),
      new THREE.MeshBasicMaterial({ color: WH, toneMapped: false }));
    hub.position.copy(O); root.add(hub);

    return { camera: [9, 5.2, 17], target: [0, 0.2, 0], fill: 0.95, tick(t) {
      driftField(field, t, 0.10, 0.45);
      free.forEach((a, k) => a.scale.setScalar(1 + Math.sin(t * 1.5 + k) * 0.035));
      lost.forEach((a, k) => a.children.forEach(c =>
        c.material.opacity = 0.44 + Math.sin(t * 1.1 + k) * 0.14));
      hub.scale.setScalar(1 + Math.sin(t * 2.3) * 0.1);
    } };
  },

  /* 2. Claims multiplying faster than anyone checks them. */
  story(root) {
    const nodes = [], pos = [], col = [];
    let seed = 7;
    const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
    (function grow(p, dir, len, depth) {
      if (depth === 0) return;
      for (let k = 0; k < (depth > 3 ? 2 : 3); k++) {
        const d = dir.clone()
          .applyAxisAngle(new THREE.Vector3(0, 0, 1), (k - 1) * 0.44 + (rnd() - 0.5) * 0.2)
          .applyAxisAngle(new THREE.Vector3(0, 1, 0), (rnd() - 0.5) * 0.95)
          .normalize();
        const q = p.clone().addScaledVector(d, len);
        pos.push(p.x, p.y, p.z, q.x, q.y, q.z);
        const checked = depth === 1 && rnd() < 0.2;
        const c = new THREE.Color(checked ? JD : AM);
        const f = 0.22 + 0.13 * (6 - depth);
        col.push(c.r * f, c.g * f, c.b * f, c.r * f, c.g * f, c.b * f);
        if (depth === 1) nodes.push({ p: q, checked });
        grow(q, d, len * 0.74, depth - 1);
      }
    })(new THREE.Vector3(-8.6, 0, 0), new THREE.Vector3(1, 0, 0), 2.9, 6);

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const tree = new THREE.LineSegments(geo,
      new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.95 }));
    root.add(tree);

    const tipGeo = new THREE.SphereGeometry(0.085, 8, 7);
    const nUn = nodes.filter(n => !n.checked).length, nOk = nodes.length - nUn;
    const amTips = new THREE.InstancedMesh(tipGeo,
      new THREE.MeshBasicMaterial({ color: AM, transparent: true, opacity: 0.8, toneMapped: false }), Math.max(1, nUn));
    const jdTips = new THREE.InstancedMesh(tipGeo,
      new THREE.MeshBasicMaterial({ color: JD_HOT, toneMapped: false }), Math.max(1, nOk));
    const d = new THREE.Object3D();
    let ia = 0, ij = 0;
    nodes.forEach(n => {
      d.position.copy(n.p); d.updateMatrix();
      if (n.checked) jdTips.setMatrixAt(ij++, d.matrix); else amTips.setMatrixAt(ia++, d.matrix);
    });
    amTips.instanceMatrix.needsUpdate = jdTips.instanceMatrix.needsUpdate = true;
    const grp = new THREE.Group(); grp.add(tree, amTips, jdTips); root.add(grp);
    root.add(softSprite(AM, 26, 0.16));

    return { camera: [0, 2.4, 20], target: [0, 0, 0], fill: 0.95, tick(t) {
      grp.rotation.y = Math.sin(t * 0.16) * 0.11;
      jdTips.scale.setScalar(1 + Math.sin(t * 1.8) * 0.14);
    } };
  },

  /* 3. One contrast, split into the part the design can see and the part it
        cannot: the decomposition, drawn. */
  alias(root) {
    const plane = subspace(9.5, 7, AM);
    plane.rotation.x = -Math.PI / 2;
    root.add(plane);
    const wash = softSprite(AM, 15, 0.26); wash.rotation.x = -Math.PI / 2; wash.position.y = -0.05;
    root.add(wash);

    const O = new THREE.Vector3(-2.4, 0, 1.6);
    const TIP = new THREE.Vector3(1.9, 4.5, -1.1);
    const SHADOW = new THREE.Vector3(TIP.x, 0, TIP.z);

    root.add(arrow(O, TIP, WH, 0.07));           // the contrast
    root.add(arrow(O, SHADOW, AM_HOT, 0.06));    // the aliased part, inside the subspace
    root.add(arrow(SHADOW, TIP, JD_HOT, 0.05));  // what survives

    const dash = new THREE.LineSegments(
      new THREE.BufferGeometry().setFromPoints([TIP, SHADOW]),
      new THREE.LineDashedMaterial({ color: 0x9fb0cc, dashSize: 0.26, gapSize: 0.2,
        transparent: true, opacity: 0.8 }));
    dash.computeLineDistances(); root.add(dash);

    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 16),
      new THREE.MeshBasicMaterial({ color: WH, toneMapped: false }));
    tip.position.copy(TIP); root.add(tip);

    const rings = [0, 1, 2].map(() => {
      const r = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.47, 56),
        new THREE.MeshBasicMaterial({ color: AM_HOT, transparent: true,
          side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
      r.rotation.x = -Math.PI / 2; r.position.copy(SHADOW);
      r.userData.noFit = true; root.add(r); return r;
    });

    return { camera: [7.5, 6.4, 10], target: [0, 1.4, 0], fill: 0.9, tick(t) {
      rings.forEach((r, k) => {
        const u = (t * 0.32 + k / 3) % 1;
        r.scale.setScalar(0.5 + u * 5.2);
        r.material.opacity = 0.55 * (1 - u);
      });
      tip.scale.setScalar(1 + Math.sin(t * 2.1) * 0.1);
    } };
  },

  /* 4. The signature an instrument leaves on everything it measures. */
  field(root) {
    const geo = new THREE.PlaneGeometry(10, 7, 44, 30);
    const base = geo.attributes.position.array.slice();
    const surf = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
      color: AM, emissive: AM, emissiveIntensity: 0.3, transparent: true, opacity: 0.2,
      side: THREE.DoubleSide, depthWrite: false, roughness: 0.4 }));
    const wire = new THREE.LineSegments(new THREE.WireframeGeometry(geo),
      new THREE.LineBasicMaterial({ color: 0xa9b6d2, transparent: true, opacity: 0.34 }));
    const sheet = new THREE.Group(); sheet.add(surf, wire);
    sheet.rotation.x = -Math.PI / 2; sheet.position.y = 1.9;
    root.add(sheet);

    const sensors = pointField(16, 1, 11, { x: 9.4, y: 0, z: 6.6 }, { color: 0x667593, r: 0.07 });
    sensors.position.y = -1.2; root.add(sensors);
    const pad = new THREE.Mesh(new THREE.PlaneGeometry(10.4, 7.4),
      new THREE.MeshBasicMaterial({ color: 0x121926, transparent: true, opacity: 0.85 }));
    pad.rotation.x = -Math.PI / 2; pad.position.y = -1.35; root.add(pad);

    const hgt = (x, z) => {
      const u = x / 10 + 0.5, v = z / 7 + 0.5;
      return Math.pow(1 - Math.min(u, v, 1 - u, 1 - v) * 2, 1.7) * 2.3;
    };
    const beams = [[-3.4, -2], [0.6, 0.4], [3.2, -1.4]].map(([x, z]) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 3.1, 8),
        new THREE.MeshBasicMaterial({ color: JD, transparent: true, opacity: 0.7, toneMapped: false }));
      m.position.set(x, 0.35, z); root.add(m);
      const dot = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 12),
        new THREE.MeshBasicMaterial({ color: JD_HOT, toneMapped: false }));
      root.add(dot); return { dot, x, z };
    });
    const wash = softSprite(AM, 16, 0.24); wash.rotation.x = -Math.PI / 2; wash.position.y = 1.4;
    root.add(wash);

    return { camera: [7, 6.6, 10.5], target: [0, 0.4, 0], fill: 0.9, tick(t) {
      const a = geo.attributes.position;
      for (let i = 0; i < a.count; i++) {
        const u = base[i * 3] / 10 + 0.5, v = base[i * 3 + 1] / 7 + 0.5;
        const e = Math.min(u, v, 1 - u, 1 - v) * 2;
        a.setZ(i, Math.pow(1 - e, 1.7) * 2.3 * (1 + Math.sin(t * 0.8 + u * 5) * 0.09));
      }
      a.needsUpdate = true; geo.computeVertexNormals();
      beams.forEach((b, k) => {
        b.dot.position.set(b.x, 1.9 + hgt(b.x, b.z) + 0.05, b.z);
        b.dot.scale.setScalar(1 + Math.sin(t * 1.6 + k) * 0.16);
      });
    } };
  },

  /* 5. A closed loop, and the gate deciding what re-enters it. */
  loop(root) {
    const R = 4.4, GATE = -Math.PI / 2;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.035, 8, 140),
      new THREE.MeshBasicMaterial({ color: 0x5b6782, toneMapped: false }));
    ring.rotation.x = Math.PI / 2; root.add(ring);

    const N = 54;
    const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.11, 9, 8),
      new THREE.MeshBasicMaterial({ toneMapped: false }), N);
    const colors = new Float32Array(N * 3);
    dots.instanceColor = new THREE.InstancedBufferAttribute(colors, 3);
    root.add(dots);

    const gate = new THREE.Group();
    [-1, 1].forEach(s => {
      const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.5, 0.16),
        new THREE.MeshBasicMaterial({ color: AM_HOT, toneMapped: false }));
      jaw.position.set(R * Math.cos(GATE), s * 1.05, R * Math.sin(GATE));
      gate.add(jaw);
    });
    root.add(gate);
    const halo = new THREE.Mesh(new THREE.RingGeometry(0.75, 0.86, 48),
      new THREE.MeshBasicMaterial({ color: AM, transparent: true, opacity: 0.55,
        side: THREE.DoubleSide, toneMapped: false }));
    halo.position.set(R * Math.cos(GATE), 0, R * Math.sin(GATE));
    halo.lookAt(0, 0, 0); root.add(halo);
    const spark = softSprite(AM, 7, 0.5);
    spark.position.set(R * Math.cos(GATE), 0, R * Math.sin(GATE));
    root.add(spark);

    const d = new THREE.Object3D();
    const rejected = new Array(N).fill(0).map((_, i) => i % 5 === 2);
    const cJ = new THREE.Color(JD_HOT), cA = new THREE.Color(AM);
    const gateA = ((GATE % TAU) + TAU) % TAU;

    return { camera: [5.5, 7.2, 9], target: [0, 0, 0], fill: 0.9, tick(t) {
      for (let i = 0; i < N; i++) {
        let a = ((i / N) * TAU + t * 0.33) % TAU;
        let past = a - gateA; if (past < 0) past += TAU;
        const out = rejected[i] && past < 1.5 ? past * 1.9 : 0;
        const rr = R + out;
        const fade = out ? Math.max(0, 1 - out / 2.6) : 1;
        d.position.set(rr * Math.cos(a), out * 0.35, rr * Math.sin(a));
        d.scale.setScalar((rejected[i] ? 0.85 : 1) * (0.6 + fade * 0.4));
        d.updateMatrix(); dots.setMatrixAt(i, d.matrix);
        const c = rejected[i] ? cA : cJ;
        colors[i * 3] = c.r * fade; colors[i * 3 + 1] = c.g * fade; colors[i * 3 + 2] = c.b * fade;
      }
      dots.instanceMatrix.needsUpdate = true;
      dots.instanceColor.needsUpdate = true;
      halo.scale.setScalar(1 + Math.sin(t * 1.9) * 0.1);
      gate.children.forEach(j => { j.scale.y = 1 + Math.sin(t * 1.9) * 0.06; });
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
  renderer.toneMappingExposure = 1.3;

  const scene = new THREE.Scene();
  const root = new THREE.Group();
  root.rotation.y = -0.22;
  scene.add(root);
  scene.add(new THREE.AmbientLight(0x93a3c6, 1.1));
  const key = new THREE.DirectionalLight(0xeaf1ff, 2.6); key.position.set(-8, 13, 9); scene.add(key);
  const rim = new THREE.DirectionalLight(0x7e95cc, 1.3); rim.position.set(9, 4, -10); scene.add(rim);

  const spec = BUILD[name](root);
  const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 400);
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
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      gBox.copy(o.geometry.boundingBox);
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
    camera.position.set(home.x + px * 2.2, home.y - py * 1.6, home.z);
    camera.lookAt(target);
    if (!REDUCED) {
      root.rotation.y = -0.22 + Math.sin(t * 0.15) * 0.06;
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
