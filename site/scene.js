/* Live scenes. Each [data-scene] gets a real 3D microplate rendered with
   three.js; the inline SVG behind it is the poster and stays visible until a
   scene is ready, so the page is complete without WebGL. Scenes build lazily
   on first intersection and stop rendering when scrolled away. */
import * as THREE from './vendor/three.module.js';

const AM = 0xf5a524, AM_HOT = 0xffd79a, JD = 0x2dd4a7;
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* SBS footprint, in centimetres so the numbers stay readable */
const PW = 12.776, PD = 8.548, PH = 1.44;
const PITCH = 0.9, WELL_R = 0.33, ROWS = 8, COLS = 12;
const U0 = -PW / 2 + 1.438, V0 = -PD / 2 + 1.124;

const onEdge = (r, c) => r === 0 || c === 0 || r === ROWS - 1 || c === COLS - 1;

function plate({ lit = onEdge, litColor = AM } = {}) {
  /* The body is solid, so anything placed inside it is invisible. The wells are
     built on the top face instead: a dark opening, a lit rim, and for the lit
     ones a burning disc just above. At this scale that reads as a recess. */
  const g = new THREE.Group();
  const dummy = new THREE.Object3D();
  const TOP = PH / 2;

  const body = new THREE.Mesh(
    new THREE.BoxGeometry(PW, PH, PD),
    new THREE.MeshStandardMaterial({ color: 0x222c3d, roughness: 0.58, metalness: 0.14 }));
  g.add(body);

  // shallow recessed deck, drawn as a face rather than a solid slab
  const deck = new THREE.Mesh(new THREE.PlaneGeometry(PW - 1.3, PD - 1.3),
    new THREE.MeshStandardMaterial({ color: 0x161d2a, roughness: 0.85 }));
  deck.rotation.x = -Math.PI / 2; deck.position.y = TOP + 0.004; g.add(deck);

  const n = ROWS * COLS;
  const opening = new THREE.InstancedMesh(new THREE.CircleGeometry(WELL_R, 22),
    new THREE.MeshStandardMaterial({ color: 0x070a10, roughness: 1 }), n);
  const inner = new THREE.InstancedMesh(new THREE.CircleGeometry(WELL_R * 0.72, 20),
    new THREE.MeshBasicMaterial({ color: 0x04070b }), n);
  const rim = new THREE.InstancedMesh(
    new THREE.TorusGeometry(WELL_R + 0.012, 0.026, 6, 24),
    new THREE.MeshStandardMaterial({ color: 0x5a6882, roughness: 0.38, metalness: 0.4 }), n);

  const litIdx = [];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (lit(r, c)) litIdx.push([r, c]);
  const liquid = new THREE.InstancedMesh(new THREE.CircleGeometry(WELL_R * 0.80, 22),
    new THREE.MeshBasicMaterial({ color: litColor, toneMapped: false }),
    Math.max(1, litIdx.length));
  const bloom = new THREE.InstancedMesh(new THREE.CircleGeometry(WELL_R * 2.5, 16),
    new THREE.MeshBasicMaterial({ color: litColor, transparent: true, opacity: 0.17,
      blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }),
    Math.max(1, litIdx.length));

  const flat = -Math.PI / 2;
  const pos = (r, c) => [U0 + c * PITCH, V0 + r * PITCH];
  let i = 0;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++, i++) {
    const [x, z] = pos(r, c);
    dummy.scale.setScalar(1);
    dummy.rotation.set(flat, 0, 0);
    dummy.position.set(x, TOP + 0.012, z); dummy.updateMatrix(); opening.setMatrixAt(i, dummy.matrix);
    dummy.position.set(x, TOP + 0.016, z); dummy.updateMatrix(); inner.setMatrixAt(i, dummy.matrix);
    dummy.rotation.set(Math.PI / 2, 0, 0);
    dummy.position.set(x, TOP + 0.022, z); dummy.updateMatrix(); rim.setMatrixAt(i, dummy.matrix);
  }
  litIdx.forEach(([r, c], k) => {
    const [x, z] = pos(r, c);
    dummy.scale.setScalar(1); dummy.rotation.set(flat, 0, 0);
    dummy.position.set(x, TOP + 0.030, z); dummy.updateMatrix(); liquid.setMatrixAt(k, dummy.matrix);
    dummy.position.set(x, TOP + 0.026, z); dummy.updateMatrix(); bloom.setMatrixAt(k, dummy.matrix);
  });
  [opening, inner, rim, liquid, bloom].forEach(m => { m.instanceMatrix.needsUpdate = true; g.add(m); });

  g.userData.liquid = liquid;
  g.userData.bloom = bloom;
  return g;
}

/* a soft additive glow sheet hovering over the lit wells */
function glow(color, w, h, opacity = 0.5) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d');
  const grd = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  const hex = '#' + color.toString(16).padStart(6, '0');
  grd.addColorStop(0, hex); grd.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = grd; x.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
    new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.userData.noFit = true;
  return m;
}

function scanBar() {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, PD + 1.2),
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = PH / 2 + 0.22;
  return m;
}

function dataPlane(k) {
  const g = new THREE.Group();
  const frame = new THREE.Mesh(new THREE.PlaneGeometry(PW, PD),
    new THREE.MeshBasicMaterial({ color: 0x101826, transparent: true, opacity: 0.30, side: THREE.DoubleSide, depthWrite: false }));
  frame.rotation.x = -Math.PI / 2; g.add(frame);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(PW, PD)),
    new THREE.LineBasicMaterial({ color: 0x3d4a5c, transparent: true, opacity: 0.55 }));
  edges.rotation.x = -Math.PI / 2; g.add(edges);
  const dummy = new THREE.Object3D();
  const dots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.11, 10),
    new THREE.MeshBasicMaterial({ color: AM, transparent: true, opacity: 0.85 }), 48);
  let i = 0;
  for (let r = 0; r < ROWS; r += 2) for (let c = 0; c < COLS; c += 2, i++) {
    const t = Math.max(0, 1 - Math.min(r, c, ROWS - 1 - r, COLS - 1 - c) / 2.6);
    dummy.position.set(U0 + c * PITCH, 0.02, V0 + r * PITCH);
    dummy.rotation.set(-Math.PI / 2, 0, 0);
    dummy.scale.setScalar(0.5 + 1.5 * t * (1 - k * 0.15));
    dummy.updateMatrix(); dots.setMatrixAt(i, dummy.matrix);
  }
  dots.instanceMatrix.needsUpdate = true; g.add(dots);
  return g;
}

function fieldMesh() {
  const W = 28, H = 20;
  const geo = new THREE.PlaneGeometry(PW, PD, W, H);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) / PW + 0.5, v = p.getY(i) / PD + 0.5;
    const e = Math.min(u, v, 1 - u, 1 - v) * 2;
    p.setZ(i, Math.pow(1 - e, 1.7) * 2.1);
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    color: AM, emissive: AM, emissiveIntensity: 0.22, transparent: true, opacity: 0.17,
    roughness: 0.4, side: THREE.DoubleSide, depthWrite: false
  }));
  const wire = new THREE.LineSegments(new THREE.WireframeGeometry(geo),
    new THREE.LineBasicMaterial({ color: 0x93a0bb, transparent: true, opacity: 0.30 }));
  const g = new THREE.Group();
  m.rotation.x = wire.rotation.x = -Math.PI / 2;
  g.add(m, wire); g.userData.geo = geo;
  return g;
}

const BUILD = {
  hero(root) {
    const p = plate(); root.add(p);
    root.add(glow(AM, PW + 3, PD + 3, 0.34).translateY(PH / 2 + 0.05));
    const bar = scanBar(); p.add(bar);
    const stack = new THREE.Group();
    for (let k = 0; k < 4; k++) {
      const d = dataPlane(k);
      d.position.set(PW * 0.62 + k * PW * 0.36, 1.1 + k * 0.72, -k * 0.3);
      d.rotation.z = -0.08; d.scale.setScalar(0.92 - k * 0.04); stack.add(d);
    }
    root.add(stack);
    return { camera: [13, 4.4, 15], target: [5.5, 0.6, 0], fill: 0.95, tick(t) {
      bar.position.x = -PW / 2 + ((t * 0.38) % 1) * PW;
      bar.material.opacity = 0.5 * Math.sin(Math.PI * ((t * 0.38) % 1)) ** 0.5;
      stack.children.forEach((d, k) => { d.position.y = 1.1 + k * 0.72 + Math.sin(t * 0.7 + k) * 0.12; });
    } };
  },
  alias(root) {
    const p = plate(); root.add(p);
    root.add(glow(AM, PW + 3, PD + 3, 0.3).translateY(PH / 2 + 0.05));
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 7.4, 8),
      new THREE.MeshBasicMaterial({ color: 0xffffff }));
    beam.position.set(U0 + 3 * PITCH, PH / 2 + 3.7, V0 + 5 * PITCH); root.add(beam);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 16),
      new THREE.MeshBasicMaterial({ color: 0xffffff }));
    tip.position.set(beam.position.x, PH / 2 + 7.4, beam.position.z); root.add(tip);
    const shadow = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.06, 0.2),
      new THREE.MeshStandardMaterial({ color: AM, emissive: AM, emissiveIntensity: 1.4 }));
    shadow.position.set(U0 + 6 * PITCH, PH / 2 + 0.12, V0 + 3.4 * PITCH);
    shadow.rotation.y = -0.44; root.add(shadow);
    const rings = [0, 1, 2].map(() => {
      const r = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.33, 48),
        new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, side: THREE.DoubleSide }));
      r.position.copy(tip.position); root.add(r); return r;
    });
    return { camera: [6.5, 13.5, 9], target: [0, 1.4, 0], fill: 0.90, fit: p, tick(t) {
      rings.forEach((r, k) => {
        const u = ((t * 0.34 + k / 3) % 1);
        r.scale.setScalar(0.6 + u * 7); r.material.opacity = 0.5 * (1 - u);
        r.lookAt(0, 40, 0);
      });
      tip.scale.setScalar(1 + Math.sin(t * 2.2) * 0.08);
    } };
  },
  field(root) {
    const p = plate(); root.add(p);
    const f = fieldMesh(); f.position.y = PH / 2 + 2.3; root.add(f);
    const base = f.userData.geo.attributes.position.array.slice();
    const probes = [[2, 2], [6, 5], [9, 3]].map(([c, r]) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 12),
        new THREE.MeshBasicMaterial({ color: JD }));
      m.position.set(U0 + c * PITCH, PH / 2 + 2.9, V0 + r * PITCH); root.add(m); return m;
    });
    return { camera: [6.5, 13, 9.5], target: [0, 1.2, 0], fill: 0.90, fit: p, tick(t) {
      const a = f.userData.geo.attributes.position;
      for (let i = 0; i < a.count; i++) a.setZ(i, base[i * 3 + 2] * (1 + Math.sin(t * 0.9 + i * 0.06) * 0.07));
      a.needsUpdate = true;
      probes.forEach((m, k) => { m.position.y = PH / 2 + 2.9 + Math.sin(t * 1.3 + k) * 0.14; });
    } };
  },
  loop(root) {
    const p = plate({ lit: (r, c) => (r * 5 + c * 3) % 7 === 0, litColor: JD });
    root.add(p);
    root.add(glow(JD, PW + 3, PD + 3, 0.26).translateY(PH / 2 + 0.05));
    const gate = new THREE.Mesh(new THREE.TorusGeometry(8.2, 0.07, 8, 96),
      new THREE.MeshStandardMaterial({ color: AM, emissive: AM, emissiveIntensity: 1.1 }));
    gate.rotation.x = Math.PI / 2; gate.position.y = PH / 2 + 0.3; root.add(gate);
    const gate2 = gate.clone(); gate2.scale.setScalar(0.72); root.add(gate2);
    return { camera: [6, 13.5, 9], target: [0, 0.8, 0], fill: 0.90, fit: p, tick(t) {
      gate.rotation.z = t * 0.22; gate2.rotation.z = -t * 0.3;
      gate.material.emissiveIntensity = 0.8 + Math.sin(t * 1.6) * 0.35;
    } };
  },
  story(root) {
    const g = new THREE.Group();
    for (let k = 0; k < 4; k++) {
      const p = plate(); p.position.set(k * PW * 1.12 - PW * 1.7, -k * 0.5, k * 1.6);
      p.scale.setScalar(1 - k * 0.07); g.add(p);
    }
    root.add(g);
    root.add(glow(AM, PW * 3.4, PD + 5, 0.2).translateY(PH / 2 + 0.05));
    return { camera: [11, 5.4, 19], target: [2, 0, 1], fill: 0.93, tick(t) {
      g.children.forEach((p, k) => { p.position.y = -k * 0.5 + Math.sin(t * 0.6 + k * 0.8) * 0.14; });
    } };
  }
};

function mount(host) {
  const name = host.dataset.scene;
  if (!BUILD[name]) return;
  const canvas = host.querySelector('canvas');
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (e) { return; }
  if (!renderer.getContext()) return;

  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.35;

  const scene = new THREE.Scene();
  const root = new THREE.Group();
  root.rotation.y = -0.42;
  scene.add(root);

  scene.add(new THREE.AmbientLight(0x93a3c6, 1.05));
  const key = new THREE.DirectionalLight(0xeaf1ff, 3.1); key.position.set(-9, 14, 8); scene.add(key);
  const rimL = new THREE.DirectionalLight(0x7e95cc, 1.5); rimL.position.set(10, 5, -10); scene.add(rimL);
  const warm = new THREE.PointLight(AM_HOT, 70, 34, 2); warm.position.set(0, 3.2, 0); scene.add(warm);

  const spec = BUILD[name](root);
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
  const home = new THREE.Vector3(...spec.camera);
  const target = new THREE.Vector3(...(spec.target || [0, 0, 0]));

  const box = new THREE.Box3(), mid = new THREE.Vector3();
  const dir = home.clone().sub(target).normalize();
  const fill = spec.fill || 0.92;          // fraction of the frame to occupy
  const corners = Array.from({ length: 8 }, () => new THREE.Vector3());

  /* Solve for the camera distance that just fits the subject.

     Fit the subject's ORIENTED box, not its world-axis box. The scene is
     rotated, so a world AABB is much larger than the content and the solver
     converges on a correct fit of the wrong shape, leaving everything small. */
  const lb = new THREE.Box3(), mInv = new THREE.Matrix4(), mTmp = new THREE.Matrix4();
  const gBox = new THREE.Box3();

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

  function frame() {
    const subject = spec.fit || root;
    const b = localBounds(subject);
    if (b.isEmpty()) return;
    for (let i = 0; i < 8; i++) corners[i].set(
      i & 1 ? b.max.x : b.min.x,
      i & 2 ? b.max.y : b.min.y,
      i & 4 ? b.max.z : b.min.z).applyMatrix4(subject.matrixWorld);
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
    frame();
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
      root.rotation.y = -0.42 + Math.sin(t * 0.17) * 0.05;
      spec.tick && spec.tick(t);
    }
    renderer.render(scene, camera);
    if (running) raf = requestAnimationFrame(loop);
  }

  function start() { if (running) return; running = true; clock.start(); loop(); }
  function stop() { running = false; cancelAnimationFrame(raf); }

  size();
  renderer.render(scene, camera);
  host.classList.add('scene-ready');
  if (REDUCED) { spec.tick && spec.tick(0); renderer.render(scene, camera); return; }
  new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? start() : stop()),
    { rootMargin: '150px' }).observe(host);
  document.addEventListener('visibilitychange', () => document.hidden ? stop() : start());
}

const hosts = [...document.querySelectorAll('[data-scene]')];
const io = new IntersectionObserver((es, obs) => {
  es.forEach(e => { if (e.isIntersecting) { obs.unobserve(e.target); mount(e.target); } });
}, { rootMargin: '400px' });
hosts.forEach(h => io.observe(h));
