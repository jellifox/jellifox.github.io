import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { CAMPUSES, LANDMARKS, MOODS } from './data.js';
import { buildProceduralCampus } from './proceduralCampus.js';

// ---------------------------------------------------------------------------
// DOM References
// ---------------------------------------------------------------------------
const canvasWrap = document.getElementById('canvas-wrap');
const markersLayer = document.getElementById('markers-layer');
const introVeil = document.getElementById('intro-veil');
const introProgressBar = document.getElementById('intro-progress-bar');
const introPhase = document.getElementById('intro-phase');
const introPct = document.getElementById('intro-pct');
const campusStrip = document.getElementById('campus-strip');
const landmarkStrip = document.getElementById('landmark-strip');
const storyCard = document.getElementById('story-card');
const cardEn = document.getElementById('card-en');
const cardTitle = document.getElementById('card-title');
const cardDesc = document.getElementById('card-desc');
const cardNote = document.getElementById('card-note');
const btnMood = document.getElementById('btn-mood');
const btnTour = document.getElementById('btn-tour');
const btnZen = document.getElementById('btn-zen');
const btnExitZen = document.getElementById('btn-exit-zen');
const btnCloseCard = document.getElementById('btn-close-card');
const btnPrev = document.getElementById('btn-prev');
const btnNext = document.getElementById('btn-next');
const dropOverlay = document.getElementById('drop-overlay');

// ---------------------------------------------------------------------------
// Scene, Camera & Renderer (Dark-Academia Golden-Dusk × Ligne Claire Pseudo-2D)
// ---------------------------------------------------------------------------
const scene = new THREE.Scene();
const currentMood = { ...MOODS.dusk };
scene.background = new THREE.Color(currentMood.skyHorizon);
scene.fog = new THREE.Fog(currentMood.fogColor, currentMood.fogNear, currentMood.fogFar);

function getDioramaFov(w, h) {
  return (w / Math.max(1, h)) < 0.85 ? 37 : 33;
}
const camera = new THREE.PerspectiveCamera(
  getDioramaFov(window.innerWidth, window.innerHeight),
  window.innerWidth / window.innerHeight,
  1.2,
  1650
);
camera.position.set(-6, 62, 142);

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = currentMood.exposure;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
canvasWrap.appendChild(renderer.domElement);

// ---------------------------------------------------------------------------
// Offscreen Normal + Depth Target for Screen-Space Ligne Claire Ink Outlines
// ---------------------------------------------------------------------------
function createNormalDepthTarget() {
  const pr = Math.min(window.devicePixelRatio, 2);
  const rt = new THREE.WebGLRenderTarget(
    Math.floor(window.innerWidth * pr),
    Math.floor(window.innerHeight * pr),
    {
      minFilter: THREE.NearestFilter,
      magFilter: THREE.NearestFilter,
      type: THREE.HalfFloatType,
    },
  );
  rt.depthTexture = new THREE.DepthTexture(rt.width, rt.height);
  rt.depthTexture.type = THREE.UnsignedIntType;
  return rt;
}

let normalDepthTarget = createNormalDepthTarget();
const normalOverrideMat = new THREE.MeshNormalMaterial();

// ---------------------------------------------------------------------------
// Post-Processing: Render -> Ligne Claire Ink Pass -> Restrained Bloom -> Output
// ---------------------------------------------------------------------------
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

const LigneClaireOutlineShader = {
  uniforms: {
    tDiffuse: { value: null },
    tNormal: { value: normalDepthTarget.texture },
    tDepth: { value: normalDepthTarget.depthTexture },
    uResolution: { value: new THREE.Vector2(normalDepthTarget.width, normalDepthTarget.height) },
    uCameraNear: { value: camera.near },
    uCameraFar: { value: camera.far },
    uInkColor: { value: new THREE.Color(currentMood.inkColor) },
    uInkOpacity: { value: currentMood.inkOpacity },
    uPixelRatio: { value: Math.min(window.devicePixelRatio, 2) },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    #include <packing>
    uniform sampler2D tDiffuse;
    uniform sampler2D tNormal;
    uniform sampler2D tDepth;
    uniform vec2 uResolution;
    uniform float uCameraNear;
    uniform float uCameraFar;
    uniform vec3 uInkColor;
    uniform float uInkOpacity;
    uniform float uPixelRatio;
    varying vec2 vUv;

    float getLinearDepth(vec2 uv) {
      float z = texture2D(tDepth, uv).x;
      float viewZ = perspectiveDepthToViewZ(z, uCameraNear, uCameraFar);
      return -viewZ;
    }

    vec3 getNormal(vec2 uv) {
      return texture2D(tNormal, uv).rgb * 2.0 - 1.0;
    }

    void main() {
      vec4 base = texture2D(tDiffuse, vUv);
      vec2 texel = (1.05 * uPixelRatio) / uResolution;

      float dC = getLinearDepth(vUv);
      if (dC > uCameraFar * 0.90) {
        gl_FragColor = base;
        return;
      }

      vec2 uv0 = vUv + vec2(-texel.x, -texel.y);
      vec2 uv1 = vUv + vec2( texel.x,  texel.y);
      vec2 uv2 = vUv + vec2( texel.x, -texel.y);
      vec2 uv3 = vUv + vec2(-texel.x,  texel.y);

      float d0 = getLinearDepth(uv0);
      float d1 = getLinearDepth(uv1);
      float d2 = getLinearDepth(uv2);
      float d3 = getLinearDepth(uv3);
      float depthDiff = sqrt(pow(d0 - d1, 2.0) + pow(d2 - d3, 2.0));
      float depthEdge = smoothstep(dC * 0.028, dC * 0.068, depthDiff);

      vec3 n0 = getNormal(uv0);
      vec3 n1 = getNormal(uv1);
      vec3 n2 = getNormal(uv2);
      vec3 n3 = getNormal(uv3);
      float normalDiff = length(n0 - n1) + length(n2 - n3);
      float normalEdge = smoothstep(0.68, 1.22, normalDiff);

      float farFade = 1.0 - smoothstep(220.0, 520.0, dC);
      float creaseFade = 1.0 - smoothstep(130.0, 320.0, dC);
      float edge = max(depthEdge * 0.92 * mix(0.45, 1.0, farFade), normalEdge * 0.50 * creaseFade);

      vec3 col = mix(base.rgb, uInkColor, clamp(edge * uInkOpacity, 0.0, 0.88));
      gl_FragColor = vec4(col, base.a);
    }
  `,
};

const outlinePass = new ShaderPass(LigneClaireOutlineShader);
composer.addPass(outlinePass);

const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  currentMood.bloomStrength,
  0.28,
  currentMood.bloomThreshold,
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

const isCoarsePointer = window.matchMedia?.('(pointer: coarse)')?.matches ?? false;
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.055;
controls.enableZoom = true;
controls.zoomSpeed = isCoarsePointer ? 1.85 : 1.4;
controls.maxPolarAngle = Math.PI * 0.455;
controls.minPolarAngle = 0.12;
controls.minDistance = 10;
controls.maxDistance = 440;
controls.panSpeed = 0.85;
controls.rotateSpeed = 0.65;
controls.touches = {
  ONE: THREE.TOUCH.ROTATE,
  TWO: THREE.TOUCH.DOLLY_PAN,
};
controls.target.set(0, 18, 4);

// Shield iOS Safari & trackpad pinch from zooming the DOM page instead of the 3D camera
['gesturestart', 'gesturechange', 'gestureend'].forEach((evt) => {
  renderer.domElement.addEventListener(evt, (e) => e.preventDefault(), { passive: false });
});
renderer.domElement.addEventListener(
  'wheel',
  (e) => {
    if (e.ctrlKey) e.preventDefault();
  },
  { passive: false },
);

// ---------------------------------------------------------------------------
// Zero-Cost O(1) Baked Terrain Heightmap Camera Guard (0 raycasts/frame!)
// Covers both Strixhaven_Full_Terrain and Continent_WesternRange up to ±640m
// via load-time triangle rasterization so low-poly outer mountains never clip.
// ---------------------------------------------------------------------------
const TH_GRID_N = 192;
const TH_HALF = 640;
const TH_SPAN = TH_HALF * 2;
const TH_CELL = TH_SPAN / TH_GRID_N;
const TH_BASE = -9.0;
const terrainHeightGrid = new Float32Array(TH_GRID_N * TH_GRID_N).fill(TH_BASE);
let hasTerrainGrid = false;

function splatTerrainPoint(wx, wy, wz) {
  const gx = Math.floor(((wx + TH_HALF) / TH_SPAN) * TH_GRID_N);
  const gz = Math.floor(((wz + TH_HALF) / TH_SPAN) * TH_GRID_N);
  if (gx >= 0 && gx < TH_GRID_N && gz >= 0 && gz < TH_GRID_N) {
    const idx = gz * TH_GRID_N + gx;
    if (wy > terrainHeightGrid[idx]) terrainHeightGrid[idx] = wy;
  }
}

function rasterizeTerrainTriangle(a, b, c) {
  splatTerrainPoint(a.x, a.y, a.z);
  splatTerrainPoint(b.x, b.y, b.z);
  splatTerrainPoint(c.x, c.y, c.z);

  const minX = Math.min(a.x, b.x, c.x);
  const maxX = Math.max(a.x, b.x, c.x);
  const minZ = Math.min(a.z, b.z, c.z);
  const maxZ = Math.max(a.z, b.z, c.z);

  const gx0 = Math.max(0, Math.floor(((minX + TH_HALF) / TH_SPAN) * TH_GRID_N));
  const gx1 = Math.min(TH_GRID_N - 1, Math.floor(((maxX + TH_HALF) / TH_SPAN) * TH_GRID_N));
  const gz0 = Math.max(0, Math.floor(((minZ + TH_HALF) / TH_SPAN) * TH_GRID_N));
  const gz1 = Math.min(TH_GRID_N - 1, Math.floor(((maxZ + TH_HALF) / TH_SPAN) * TH_GRID_N));
  if (gx0 > gx1 || gz0 > gz1) return;

  const denom = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z);
  if (Math.abs(denom) < 1e-6) return;
  const invDenom = 1.0 / denom;
  const maxY = Math.max(a.y, b.y, c.y);

  for (let gz = gz0; gz <= gz1; gz++) {
    const wz = -TH_HALF + (gz + 0.5) * TH_CELL;
    const rowOff = gz * TH_GRID_N;
    for (let gx = gx0; gx <= gx1; gx++) {
      const wx = -TH_HALF + (gx + 0.5) * TH_CELL;
      const w0 = ((b.z - c.z) * (wx - c.x) + (c.x - b.x) * (wz - c.z)) * invDenom;
      if (w0 < -0.06) continue;
      const w1 = ((c.z - a.z) * (wx - c.x) + (a.x - c.x) * (wz - c.z)) * invDenom;
      if (w1 < -0.06) continue;
      const w2 = 1.0 - w0 - w1;
      if (w2 < -0.06) continue;
      const y = Math.min(maxY, w0 * a.y + w1 * b.y + w2 * c.y);
      const idx = rowOff + gx;
      if (y > terrainHeightGrid[idx]) terrainHeightGrid[idx] = y;
    }
  }
}

function bakeTerrainHeightGrid(root) {
  terrainHeightGrid.fill(TH_BASE);
  root.updateMatrixWorld(true);
  const vA = new THREE.Vector3();
  const vB = new THREE.Vector3();
  const vC = new THREE.Vector3();
  let found = false;

  root.traverse((child) => {
    if (!child.isMesh || !child.geometry?.attributes?.position) return;
    const isGround = child.name.includes('Terrain') || child.name.includes('Continent');
    if (!isGround) return;
    found = true;
    const pos = child.geometry.attributes.position;
    const index = child.geometry.index;
    const mat = child.matrixWorld;
    if (index) {
      const count = index.count;
      for (let i = 0; i + 2 < count; i += 3) {
        vA.fromBufferAttribute(pos, index.getX(i)).applyMatrix4(mat);
        vB.fromBufferAttribute(pos, index.getX(i + 1)).applyMatrix4(mat);
        vC.fromBufferAttribute(pos, index.getX(i + 2)).applyMatrix4(mat);
        rasterizeTerrainTriangle(vA, vB, vC);
      }
    } else {
      const count = pos.count;
      for (let i = 0; i + 2 < count; i += 3) {
        vA.fromBufferAttribute(pos, i).applyMatrix4(mat);
        vB.fromBufferAttribute(pos, i + 1).applyMatrix4(mat);
        vC.fromBufferAttribute(pos, i + 2).applyMatrix4(mat);
        rasterizeTerrainTriangle(vA, vB, vC);
      }
    }
  });

  if (found) {
    // 1 fast 3x3 max-dilation pass (~7-10m lateral cliff buffer) so camera near-plane never grazes slopes
    const src = new Float32Array(terrainHeightGrid);
    for (let gz = 0; gz < TH_GRID_N; gz++) {
      for (let gx = 0; gx < TH_GRID_N; gx++) {
        let m = src[gz * TH_GRID_N + gx];
        for (let dz = -1; dz <= 1; dz++) {
          const nz = gz + dz;
          if (nz < 0 || nz >= TH_GRID_N) continue;
          for (let dx = -1; dx <= 1; dx++) {
            const nx = gx + dx;
            if (nx < 0 || nx >= TH_GRID_N) continue;
            const val = src[nz * TH_GRID_N + nx];
            if (val > m) m = val;
          }
        }
        terrainHeightGrid[gz * TH_GRID_N + gx] = m;
      }
    }
  }
  hasTerrainGrid = found;
}

function sampleTerrainFloor(wx, wz) {
  if (!hasTerrainGrid) return TH_BASE;
  const fx = ((wx + TH_HALF) / TH_SPAN) * TH_GRID_N - 0.5;
  const fz = ((wz + TH_HALF) / TH_SPAN) * TH_GRID_N - 0.5;
  const x0 = Math.max(0, Math.min(TH_GRID_N - 2, Math.floor(fx)));
  const z0 = Math.max(0, Math.min(TH_GRID_N - 2, Math.floor(fz)));
  const tx = Math.max(0, Math.min(1, fx - x0));
  const tz = Math.max(0, Math.min(1, fz - z0));
  const i00 = z0 * TH_GRID_N + x0;
  const h00 = terrainHeightGrid[i00];
  const h10 = terrainHeightGrid[i00 + 1];
  const h01 = terrainHeightGrid[i00 + TH_GRID_N];
  const h11 = terrainHeightGrid[i00 + TH_GRID_N + 1];
  const hx0 = h00 + (h10 - h00) * tx;
  const hx1 = h01 + (h11 - h01) * tx;
  return hx0 + (hx1 - hx0) * tz;
}

function enforceCameraBounds() {
  // Prevent panning target underground or off the island
  const tx = THREE.MathUtils.clamp(controls.target.x, -190, 190);
  const tz = THREE.MathUtils.clamp(controls.target.z, -190, 190);
  const ty = THREE.MathUtils.clamp(controls.target.y, -4, 58);
  let adjusted = tx !== controls.target.x || ty !== controls.target.y || tz !== controls.target.z;
  controls.target.set(tx, ty, tz);

  // Keep camera strictly above local terrain + western continental mountain shell & ocean water
  const minCamY = Math.max(2.5, sampleTerrainFloor(camera.position.x, camera.position.z) + 6.5);
  if (camera.position.y < minCamY) {
    camera.position.y = minCamY;
    adjusted = true;
  }
  if (adjusted) {
    camera.lookAt(controls.target);
  }
}

// ---------------------------------------------------------------------------
// Dark-Academia Twilight Sky Dome
// ---------------------------------------------------------------------------
const skyUniforms = {
  uTop: { value: new THREE.Color(currentMood.skyTop) },
  uMid: { value: new THREE.Color(currentMood.skyMid) },
  uHorizon: { value: new THREE.Color(currentMood.skyHorizon) },
  uCloudColor: { value: new THREE.Color(currentMood.cloudColor) },
  uCloudLit: { value: new THREE.Color(currentMood.cloudLit) },
  uStarAlpha: { value: currentMood.starAlpha },
  uSunDir: { value: new THREE.Vector3(...currentMood.sunPos).normalize() },
};

const skyDome = new THREE.Mesh(
  new THREE.SphereGeometry(980, 48, 28),
  new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: skyUniforms,
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        vec4 wp = modelMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform vec3 uTop;
      uniform vec3 uMid;
      uniform vec3 uHorizon;
      uniform vec3 uCloudColor;
      uniform vec3 uCloudLit;
      uniform float uStarAlpha;
      uniform vec3 uSunDir;
      varying vec3 vDir;

      float hash21(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
        return fract(p.x * p.y);
      }

      void main() {
        vec3 d = normalize(vDir);
        float h = d.y;
        vec3 col = mix(uHorizon, uMid, smoothstep(-0.02, 0.18, h));
        col = mix(col, uTop, smoothstep(0.16, 0.68, h));

        float sunAmt = max(0.0, dot(d, normalize(vec3(uSunDir.x, max(0.05, uSunDir.y * 0.4), uSunDir.z))));
        col += uHorizon * pow(sunAmt, 5.0) * 0.24 * smoothstep(0.45, -0.05, h);

        float ang = atan(d.z, d.x);
        float wave1 = sin(ang * 4.0 + 0.5) * 0.032 + sin(ang * 9.0 - 1.3) * 0.016 + cos(ang * 15.0 + 2.2) * 0.008;
        float band1 = smoothstep(0.14 + wave1, 0.12 + wave1, h) * smoothstep(0.04 + wave1 * 0.5, 0.075 + wave1 * 0.5, h);
        float wave2 = sin(ang * 3.0 - 1.0) * 0.045 + cos(ang * 7.0 + 0.7) * 0.022;
        float band2 = smoothstep(0.27 + wave2, 0.24 + wave2, h) * smoothstep(0.18 + wave2 * 0.6, 0.21 + wave2 * 0.6, h);

        vec3 cCol1 = mix(uCloudLit, uCloudColor, smoothstep(0.05, 0.14, h));
        vec3 cCol2 = mix(uCloudLit, uCloudColor, 0.72);
        col = mix(col, cCol1, band1 * 0.58);
        col = mix(col, cCol2, band2 * 0.42);

        if (uStarAlpha > 0.02 && h > 0.18) {
          vec2 sg = floor(vec2(ang * 46.0, h * 92.0));
          float st = hash21(sg);
          float twinkle = step(0.992, st) * smoothstep(0.18, 0.52, h);
          col += vec3(1.0, 0.94, 0.82) * twinkle * uStarAlpha * 0.75;
        }

        gl_FragColor = vec4(col, 1.0);
      }
    `,
  }),
);
skyDome.frustumCulled = false;
scene.add(skyDome);

// ---------------------------------------------------------------------------
// Lighting & 4-Step Chiaroscuro Cel Gradient Ramp
// ---------------------------------------------------------------------------
const hemiLight = new THREE.HemisphereLight(
  currentMood.hemiSky,
  currentMood.hemiGround,
  currentMood.hemiIntensity,
);
scene.add(hemiLight);

const sunLight = new THREE.DirectionalLight(currentMood.sunColor, currentMood.sunIntensity);
sunLight.position.set(...currentMood.sunPos);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 20;
sunLight.shadow.camera.far = 650;
const sd = 225;
sunLight.shadow.camera.left = -sd;
sunLight.shadow.camera.right = sd;
sunLight.shadow.camera.top = sd;
sunLight.shadow.camera.bottom = -sd;
sunLight.shadow.bias = -0.0007;
sunLight.shadow.normalBias = 0.18;
scene.add(sunLight);

const snarlLight = new THREE.PointLight('#ffd073', 4.0, 85, 1.3);
snarlLight.position.set(0, 34, 0);
scene.add(snarlLight);

function createCelGradientMap() {
  const steps = new Uint8Array([
    118, 118, 118, 255,
    176, 176, 176, 255,
    226, 226, 226, 255,
    255, 255, 255, 255,
  ]);
  const tex = new THREE.DataTexture(steps, 4, 1, THREE.RGBAFormat);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}
const celGradientMap = createCelGradientMap();

// ---------------------------------------------------------------------------
// Multi-Biome Cel Water (Organic 2D fBm — ZERO Periodic Stripes!)
// ---------------------------------------------------------------------------
const shaderTime = { value: 0 };

function createCelWaterfallMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: shaderTime,
      uAqua: { value: new THREE.Color('#5cb8c4') },
      uFoam: { value: new THREE.Color('#e6f7fa') },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uAqua;
      uniform vec3 uFoam;
      varying vec2 vUv;
      void main() {
        // vUv.y = 0.0 at TOP crest, 1.0 at BOTTOM plunge splash (downward flow!)
        float vDown = vUv.y;
        float streak1 = sin(vUv.x * 22.0 + sin(vDown * 6.0 - uTime * 3.0) * 0.7) * 0.5 + 0.5;
        float streak2 = sin(vDown * 16.0 - uTime * 4.6 + sin(vUv.x * 12.0)) * 0.5 + 0.5;
        float raw = streak1 * 0.65 + streak2 * 0.35;
        float band = step(0.52, raw) * 0.45 + step(0.78, raw) * 0.55;
        float topLip = smoothstep(0.16, 0.0, vDown) * 0.85;
        float botSplash = smoothstep(0.78, 0.99, vDown);
        vec3 col = mix(uAqua, uFoam, clamp(band * 0.72 + topLip + botSplash, 0.0, 1.0));
        float edge = smoothstep(0.0, 0.11, vUv.x) * smoothstep(1.0, 0.89, vUv.x);
        gl_FragColor = vec4(col, (0.84 + 0.16 * botSplash) * edge);
      }
    `,
  });
}

function createCelLagoonMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      uTime: shaderTime,
      uDeep: { value: new THREE.Color(currentMood.waterDeep) },
      uMid: { value: new THREE.Color(currentMood.waterMid) },
      uShallow: { value: new THREE.Color(currentMood.waterShallow) },
      uFoam: { value: new THREE.Color('#d9f0f2') },
      uSunTint: { value: new THREE.Color(currentMood.waterSunTint) },
      uHorizon: { value: new THREE.Color(currentMood.fogColor) },
      uBayouDeep: { value: new THREE.Color('#13332d') },
      uBayouGlow: { value: new THREE.Color('#30b59e') },
    },
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uDeep;
      uniform vec3 uMid;
      uniform vec3 uShallow;
      uniform vec3 uFoam;
      uniform vec3 uSunTint;
      uniform vec3 uHorizon;
      uniform vec3 uBayouDeep;
      uniform vec3 uBayouGlow;
      varying vec3 vWorldPos;

      float hash2(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }

      float vnoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        float a = hash2(i);
        float b = hash2(i + vec2(1.0, 0.0));
        float c = hash2(i + vec2(0.0, 1.0));
        float d = hash2(i + vec2(1.0, 1.0));
        return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
      }

      float fbm(vec2 p) {
        float v = 0.0;
        v += 0.55 * vnoise(p);
        v += 0.30 * vnoise(p * 2.1 + vec2(4.7, -3.1));
        v += 0.15 * vnoise(p * 4.3 + vec2(-2.3, 6.2));
        return v;
      }

      void main() {
        float r = length(vWorldPos.xz);
        float n1 = fbm(vWorldPos.xz * 0.028 + vec2(uTime * 0.08, -uTime * 0.05));
        float n2 = fbm(vWorldPos.xz * 0.065 + vec2(-uTime * 0.12, uTime * 0.07));
        float wavePatch = smoothstep(0.54, 0.60, n1 * 0.65 + n2 * 0.35);

        float nearShore = max(
          exp(-pow((r - 24.8) / 4.2, 2.0)),
          exp(-pow((r - 49.0) / 5.0, 2.0))
        );

        vec3 col = mix(uDeep, uMid, clamp(wavePatch * 0.55 + smoothstep(0.18, 0.28, nearShore), 0.0, 1.0));
        col = mix(col, uShallow, smoothstep(0.52, 0.64, nearShore));

        float foamEdge = smoothstep(0.76, 0.85, nearShore + (n2 - 0.5) * 0.18);
        col = mix(col, uFoam, foamEdge * 0.78);

        float seMask = smoothstep(58.0, 125.0, vWorldPos.x) * smoothstep(22.0, 96.0, vWorldPos.z);
        if (seMask > 0.01) {
          float mist = fbm(vWorldPos.xz * 0.032 + vec2(uTime * 0.04, uTime * 0.06));
          float glowPool = smoothstep(0.52, 0.74, mist);
          vec3 bayouCol = mix(uBayouDeep, uBayouGlow, glowPool * 0.62 + 0.08);
          col = mix(col, bayouCol, seMask * 0.86);
        }

        float openSea = smoothstep(140.0, 260.0, r);
        float fineGlint = smoothstep(0.70, 0.78, fbm(vec2(vWorldPos.x * 0.04, vWorldPos.z * 0.16) + vec2(uTime * 0.1, 0.0)));
        col = mix(col, mix(uMid, uSunTint, 0.45), openSea * (0.28 + 0.18 * fineGlint));

        float dist = length(cameraPosition - vWorldPos);
        float farFade = smoothstep(300.0, 680.0, dist);
        col = mix(col, uHorizon, farFade * 0.88);
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
}

// ---------------------------------------------------------------------------
// Arcane Golden Motes (Snarl) + Emerald Spores (Witherbloom) + Ice/Fire Embers (Prismari)
// ---------------------------------------------------------------------------
const moteCount = 210;
const moteGeo = new THREE.BufferGeometry();
const motePos = new Float32Array(moteCount * 3);
const motePhase = new Float32Array(moteCount);
const moteCol = new Float32Array(moteCount * 3);
const goldC = new THREE.Color('#ffe89e');
const sporeC = new THREE.Color('#5ef0d4');
const prismIceC = new THREE.Color('#78f0ff');
const prismFireC = new THREE.Color('#ff984f');

for (let i = 0; i < moteCount; i++) {
  if (i < 85) {
    // Central Biblioplex Snarl golden motes
    const rad = 3 + Math.random() * 16;
    const ang = Math.random() * Math.PI * 2;
    motePos[i * 3] = Math.cos(ang) * rad;
    motePos[i * 3 + 1] = 30 + Math.random() * 20;
    motePos[i * 3 + 2] = Math.sin(ang) * rad;
    moteCol[i * 3] = goldC.r;
    moteCol[i * 3 + 1] = goldC.g;
    moteCol[i * 3 + 2] = goldC.b;
  } else if (i < 150) {
    // Witherbloom SE Bayou glowing emerald spores
    motePos[i * 3] = 95 + Math.random() * 90;
    motePos[i * 3 + 1] = -6 + Math.random() * 14;
    motePos[i * 3 + 2] = 45 + Math.random() * 95;
    moteCol[i * 3] = sporeC.r;
    moteCol[i * 3 + 1] = sporeC.g;
    moteCol[i * 3 + 2] = sporeC.b;
  } else {
    // Prismari SW Cliffside mad-artist elemental ice & fire embers
    motePos[i * 3] = -182 + Math.random() * 88;
    motePos[i * 3 + 1] = 16 + Math.random() * 20;
    motePos[i * 3 + 2] = 56 + Math.random() * 106;
    const c = i % 2 === 0 ? prismIceC : prismFireC;
    moteCol[i * 3] = c.r;
    moteCol[i * 3 + 1] = c.g;
    moteCol[i * 3 + 2] = c.b;
  }
  motePhase[i] = Math.random() * Math.PI * 2;
}
moteGeo.setAttribute('position', new THREE.BufferAttribute(motePos, 3));
moteGeo.setAttribute('aPhase', new THREE.BufferAttribute(motePhase, 1));
moteGeo.setAttribute('color', new THREE.BufferAttribute(moteCol, 3));

const motes = new THREE.Points(
  moteGeo,
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    vertexColors: true,
    uniforms: { uTime: shaderTime },
    vertexShader: `
      attribute float aPhase;
      uniform float uTime;
      varying float vAlpha;
      varying vec3 vCol;
      void main() {
        vCol = color;
        vec3 p = position;
        p.y += sin(uTime * 0.6 + aPhase) * 1.2;
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        gl_PointSize = clamp(140.0 / -mv.z, 2.2, 6.0);
        vAlpha = 0.28 + 0.48 * sin(uTime * 1.5 + aPhase * 2.0);
        gl_Position = projectionMatrix * mv;
      }
    `,
    fragmentShader: `
      varying float vAlpha;
      varying vec3 vCol;
      void main() {
        float dist = length(gl_PointCoord - vec2(0.5));
        if (dist > 0.5) discard;
        gl_FragColor = vec4(vCol, smoothstep(0.5, 0.05, dist) * vAlpha);
      }
    `,
  }),
);
scene.add(motes);

// ---------------------------------------------------------------------------
// Localized Ground-Hugging Swamp Mist (Strictly Witherbloom SE Bayou ONLY!)
// ---------------------------------------------------------------------------
const bayouMistMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  side: THREE.DoubleSide,
  uniforms: {
    uTime: shaderTime,
    uMistColor: { value: new THREE.Color('#8ec2b4') },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform vec3 uMistColor;
    varying vec2 vUv;
    float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float vnoise(vec2 p) {
      vec2 i = floor(p); vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x),
        mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x),
        f.y
      );
    }
    void main() {
      float d = length(vUv - vec2(0.5)) * 2.0;
      float radial = smoothstep(1.0, 0.18, d);
      float wisp = vnoise(vUv * 4.2 + vec2(uTime * 0.055, -uTime * 0.035)) * 0.65
                 + vnoise(vUv * 8.5 + vec2(-uTime * 0.04, uTime * 0.045)) * 0.35;
      float alpha = radial * smoothstep(0.28, 0.82, wisp) * 0.25;
      if (alpha < 0.005) discard;
      gl_FragColor = vec4(uMistColor, alpha);
    }
  `,
});

const bayouMistMeshes = [];
for (const [mx, my, mz, rad] of [
  [158, -7.8, 56, 38],
  [168, -7.2, 72, 42],
  [142, -7.6, 82, 36],
  [124, -7.4, 96, 34],
  [156, -6.9, 108, 40],
  [114, -7.9, 64, 30],
]) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(rad, rad), bayouMistMat);
  m.rotation.x = -Math.PI * 0.5;
  m.position.set(mx, my, mz);
  scene.add(m);
  bayouMistMeshes.push(m);
}

// ---------------------------------------------------------------------------
// State: Loaded World, Anchors & Two-Level 6-Campus Navigation
// ---------------------------------------------------------------------------
let worldRoot = null;
const floatNodes = [];
const spinNodes = [];
const emissiveMats = [];
const waterMaterials = [];
const excludeFromOutline = [skyDome, motes, ...bayouMistMeshes];
const anchors = new Map();

let activeCampusId = 'all';
let activeLandmarkId = null;
let isTouring = false;
let tourTimer = 0;

const flight = {
  active: false,
  elapsed: 0,
  duration: 1.75,
  startPos: new THREE.Vector3(),
  endPos: new THREE.Vector3(),
  startTarget: new THREE.Vector3(),
  endTarget: new THREE.Vector3(),
};

const moodLerp = {
  active: false,
  target: MOODS.dusk,
  skyTop: new THREE.Color(),
  skyMid: new THREE.Color(),
  skyHorizon: new THREE.Color(),
  cloudColor: new THREE.Color(),
  cloudLit: new THREE.Color(),
  fogColor: new THREE.Color(),
  sunColor: new THREE.Color(),
  hemiSky: new THREE.Color(),
  hemiGround: new THREE.Color(),
  inkColor: new THREE.Color(),
  waterDeep: new THREE.Color(),
  waterMid: new THREE.Color(),
  waterShallow: new THREE.Color(),
  waterSunTint: new THREE.Color(),
  sunPos: new THREE.Vector3(),
};

function resetDefaultAnchors() {
  anchors.clear();
  for (const c of CAMPUSES) {
    anchors.set(c.anchorId, {
      poi: new THREE.Vector3(...c.poi),
      cam: new THREE.Vector3(...c.cam),
    });
  }
  for (const l of LANDMARKS) {
    anchors.set(l.id, {
      poi: new THREE.Vector3(...l.poi),
      cam: new THREE.Vector3(...l.cam),
    });
  }
}
resetDefaultAnchors();

function mountWorld(object, sourceLabel) {
  if (worldRoot) scene.remove(worldRoot);
  worldRoot = object;
  floatNodes.length = 0;
  spinNodes.length = 0;
  emissiveMats.length = 0;
  waterMaterials.length = 0;
  excludeFromOutline.length = 0;
  excludeFromOutline.push(skyDome, motes, ...bayouMistMeshes);
  resetDefaultAnchors();

  const waterfallMat = createCelWaterfallMaterial();
  const lagoonMat = createCelLagoonMaterial();
  waterMaterials.push(lagoonMat);

  object.updateMatrixWorld(true);
  const worldPos = new THREE.Vector3();
  const dawnbowPhases = new Map();

  object.traverse((child) => {
    const name = child.name || '';

    if (name.startsWith('POI_')) {
      const key = name.slice(4);
      if (anchors.has(key)) {
        child.getWorldPosition(worldPos);
        anchors.get(key).poi.copy(worldPos);
      }
    } else if (name.startsWith('CAM_')) {
      const key = name.slice(4);
      if (anchors.has(key)) {
        child.getWorldPosition(worldPos);
        anchors.get(key).cam.copy(worldPos);
      }
    }

    if (name.startsWith('FLOAT_')) {
      const m = name.match(/(\d+)$/);
      const idxKey = m ? m[1] : name;
      let phase = Math.random() * Math.PI * 2;
      if (name.includes('Dawnbow_Rock_') || name.includes('Dawnbow_Rune_')) {
        if (!dawnbowPhases.has(idxKey)) dawnbowPhases.set(idxKey, Number(idxKey) * 0.55);
        phase = dawnbowPhases.get(idxKey);
      }
      const isCrystal = name.includes('Stadium_') || name.includes('Arithmodrome');
      floatNodes.push({
        obj: child,
        baseY: child.position.y,
        phase,
        amp: isCrystal ? 0.65 : 0.35,
        speed: isCrystal ? 1.1 : 0.65,
      });
    } else if (name.startsWith('SPIN_')) {
      const isVortex = name.includes('Furygale_Vortex');
      const isYOnly =
        isVortex ||
        name.includes('Quandrix_Torus') ||
        name.includes('RoseStage_Dais') ||
        name.includes('Astrolabe') ||
        name.includes('WindMobile');
      spinNodes.push({
        obj: child,
        speedY: isVortex
          ? (name.endsWith('_2') ? -0.95 : 1.25)
          : (name.includes('WindMobile') ? 0.55 : (isYOnly ? 0.24 : (name.includes('Ring_2') ? -0.52 : 0.40))),
        speedX: isYOnly ? 0.0 : (name.includes('Ring') ? 0.18 : 0.10),
      });
    }

    if (child.isMesh) {
      if (name.startsWith('WATERFALL_')) {
        child.material = waterfallMat;
        child.castShadow = false;
        child.receiveShadow = false;
        excludeFromOutline.push(child);
        return;
      }
      if (name.includes('Lagoon_Water') || name.includes('Commons_Pools')) {
        child.material = lagoonMat;
        child.castShadow = false;
        child.receiveShadow = true;
        // Keep water IN the depth/normal pass so it cleanly occludes underwater pier pilings,
        // submerged bog roots, and the outer underwater terrain disk rim!
        return;
      }

      const origMat = Array.isArray(child.material) ? child.material[0] : child.material;
      const isEmissive = origMat && origMat.emissive && origMat.emissive.getHex() !== 0x000000;

      if (isEmissive) {
        const isWindowOrRune =
          name.includes('Window') ||
          name.includes('Rune') ||
          name.includes('Vein') ||
          name.includes('Lantern') ||
          name.includes('Biolum');
        const clampedBase = isWindowOrRune
          ? Math.min(origMat.emissiveIntensity ?? 0.72, 0.76)
          : Math.min(origMat.emissiveIntensity ?? 1.15, 1.32);
        origMat.userData.baseEmissive = clampedBase;
        origMat.userData.maxEmissive = isWindowOrRune ? 0.92 : 1.55;
        origMat.emissiveIntensity = Math.min(origMat.userData.maxEmissive, clampedBase * currentMood.emissiveBoost);
        emissiveMats.push(origMat);
        if (
          name.includes('Rune') ||
          name.includes('Vein') ||
          name.includes('Snarl') ||
          name.includes('Window') ||
          name.includes('Flame') ||
          name.includes('Brazier') ||
          name.includes('Lantern') ||
          name.includes('Biolum') ||
          name.includes('Pool') ||
          name.includes('Glow') ||
          name.includes('Spirit') ||
          name.includes('Cracks')
        ) {
          excludeFromOutline.push(child);
        }
        child.castShadow = false;
        child.receiveShadow = false;
      } else {
        const hasVC = Boolean(child.geometry.attributes.color);
        const isTerrain = name.includes('Terrain') || name.includes('Continent');
        const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
        const mapTex = origMat?.map || null;
        const normalTex = origMat?.normalMap || null;
        if (mapTex) {
          mapTex.wrapS = THREE.RepeatWrapping;
          mapTex.wrapT = THREE.RepeatWrapping;
          mapTex.anisotropy = maxAniso;
          mapTex.needsUpdate = true;
        }
        if (normalTex) {
          normalTex.wrapS = THREE.RepeatWrapping;
          normalTex.wrapT = THREE.RepeatWrapping;
          normalTex.anisotropy = maxAniso;
          normalTex.needsUpdate = true;
        }
        child.material = new THREE.MeshToonMaterial({
          color: hasVC ? 0xffffff : (origMat?.color || 0xcbbba0),
          vertexColors: hasVC,
          map: mapTex,
          normalMap: normalTex,
          normalScale: new THREE.Vector2(0.38, 0.38),
          gradientMap: celGradientMap,
          side: THREE.FrontSide,
        });
        child.castShadow = !isTerrain;
        child.receiveShadow = true;
      }
    }
  });

  const snarlObj = object.getObjectByName('SPIN_Snarl_Core');
  if (snarlObj) snarlObj.getWorldPosition(snarlLight.position);

  scene.add(worldRoot);
  bakeTerrainHeightGrid(worldRoot);
}

// ---------------------------------------------------------------------------
// GLB Loader (with Draco support & Minimalist 1px Hairline Progress)
// ---------------------------------------------------------------------------
const gltfLoader = new GLTFLoader();
const dracoLoader = new DRACOLoader();
dracoLoader.setDecoderPath('https://unpkg.com/three@0.170.0/examples/jsm/libs/draco/gltf/');
gltfLoader.setDRACOLoader(dracoLoader);

let loadTargetPct = 0.08;
let loadShownPct = 0.0;
let loadReady = false;
let introDismissed = false;
const introStartMs = performance.now();
const prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function tickIntroLoader() {
  if (introDismissed) return;
  const elapsed = performance.now() - introStartMs;
  if (!loadReady) {
    loadTargetPct = Math.max(loadTargetPct, Math.min(0.86, 0.12 + (elapsed / 4000) * 0.74));
  } else {
    loadTargetPct = 1.0;
  }
  const ease = loadReady ? 0.2 : 0.1;
  loadShownPct += (loadTargetPct - loadShownPct) * ease;
  if (loadReady && 1.0 - loadShownPct < 0.008) {
    loadShownPct = 1.0;
  }
  const clamped = Math.max(0, Math.min(1, loadShownPct));
  if (introProgressBar) {
    introProgressBar.style.transform = `scaleX(${clamped.toFixed(4)})`;
  }
  const intPct = Math.round(clamped * 100);
  if (introPct) {
    introPct.textContent = `${String(intPct).padStart(2, '0')}%`;
  }
  if (introPhase) {
    if (intPct < 32) introPhase.textContent = '校准星拱仪';
    else if (intPct < 72) introPhase.textContent = '绘制六大校区';
    else if (intPct < 98) introPhase.textContent = '点亮暮金灯火';
    else introPhase.textContent = '踏入书院';
  }

  const minHoldMs = prefersReducedMotion ? 80 : 920;
  if (loadReady && loadShownPct >= 0.995 && elapsed >= minHoldMs) {
    introDismissed = true;
    window.setTimeout(() => {
      introVeil.classList.add('is-done');
      document.body.classList.remove('is-loading');
    }, prefersReducedMotion ? 30 : 140);
    return;
  }
  requestAnimationFrame(tickIntroLoader);
}
requestAnimationFrame(tickIntroLoader);

function loadCampusGLB(url, label, allowFallback = false) {
  gltfLoader.load(
    url,
    (gltf) => {
      mountWorld(gltf.scene, label);
      selectCampus('all', false);
      dismissIntro();
    },
    (xhr) => {
      if (xhr && xhr.lengthComputable && xhr.total > 0) {
        const ratio = Math.min(0.94, (xhr.loaded / xhr.total) * 0.92);
        loadTargetPct = Math.max(loadTargetPct, ratio);
      }
    },
    () => {
      if (allowFallback) {
        mountWorld(buildProceduralCampus(), '预览白模 · 等待导出 Blender GLB');
        selectCampus('all', false);
        dismissIntro();
      }
    },
  );
}

function dismissIntro() {
  loadReady = true;
  loadTargetPct = 1.0;
}

// ---------------------------------------------------------------------------
// Two-Level Peer Campus -> Landmark Navigation UI + Smart 3D Pins
// ---------------------------------------------------------------------------
const campusButtons = new Map();
const campusPinMap = new Map();
const landmarkPinMap = new Map();

const COMPACT_CAMPUS_LABELS = {
  all: '全景',
  central: '中心',
  silverquill: '银毫',
  quandrix: '量析',
  witherbloom: '靡华',
  prismari: '粹丽',
  lorehold: '衡鉴',
};

// Authentic Minimalist SVG Emblems based on Official Strixhaven University Owl & 5 College Crests
const CAMPUS_CREST_SVGS = {
  // Strixhaven Spread-Winged Owl Crest (University Symbol)
  all: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.2"/><path d="M12 3.8v16.4M3.8 12h16.4"/><path d="M6.4 6.4l11.2 11.2M17.6 6.4L6.4 17.6" opacity="0.45"/></svg>`,
  central: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.5 6.5L12 8.5l2.5-2"/><path d="M12 8.5c-2.2 0-3.4 1.6-3.2 4.1.2 2.4 1.5 4.4 3.2 6.2 1.7-1.8 3-3.8 3.2-6.2.2-2.5-1-4.1-3.2-4.1Z"/><path d="M8.8 10.6C6.4 9.5 4.2 8.2 2.8 6.8c.3 3.2 2.1 5.6 5.4 6.7"/><path d="M15.2 10.6c2.4-1.1 4.6-2.4 6-3.8-.3 3.2-2.1 5.6-5.4 6.7"/><circle cx="10.8" cy="11.2" r="0.65" fill="currentColor"/><circle cx="13.2" cy="11.2" r="0.65" fill="currentColor"/></svg>`,
  // Silverquill — Sharp Double-Winged Calligraphy Pen Nib & Ink Spine
  silverquill: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5L16.2 12L12 21.5L7.8 12Z"/><path d="M12 2.5V12"/><circle cx="12" cy="13.2" r="1.2" fill="currentColor"/><path d="M7.8 12C5.2 10.5 3.6 8.2 3.2 5.4c2.4 1 4.2 2.4 5.5 4.1"/><path d="M16.2 12c2.6-1.5 4.2-3.8 4.6-6.6-2.4 1-4.2 2.4-5.5 4.1"/></svg>`,
  // Quandrix — Ringed Mathematical Hourglass & Fractal Knot
  quandrix: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="6.8"/><path d="M6.8 4.2h10.4L7.2 19.8h9.6Z"/><path d="M12 2.6v3.2M12 18.2v3.2"/></svg>`,
  // Witherbloom — Twin Curling Swamp Fronds Cradling Life-Essence Vessel
  witherbloom: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4.2c-2.5 3.2-3.6 5.8-3.6 8.2a3.6 3.6 0 0 0 7.2 0c0-2.4-1.1-5-3.6-8.2Z"/><path d="M8.4 13.8C5.4 13.4 3.5 11.2 3.6 8.2c.1-2.2 1.8-3.6 3.8-3.2"/><path d="M15.6 13.8c3-.4 4.9-2.6 4.8-5.6-.1-2.2-1.8-3.6-3.8-3.2"/><path d="M12 16v4.6M9.6 18.8h4.8"/></svg>`,
  // Prismari — Interlocking Elemental Wave Swirl & Forked Flame
  prismari: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.2 3.2c2.6 2.6 4.4 5.4 3.4 8.6-.8 2.4-3.2 3.6-5.2 2.4-1.6-1-1.6-3.1-.1-4.1"/><path d="M10.8 20.8c-3.4-1.8-5.4-5.2-4.6-8.8.7-3.1 3.3-5.2 6.4-4.8"/><path d="M13.5 19.8c2.6-1 4.8-3.4 5-6.4"/></svg>`,
  // Lorehold — Eight-Pointed Archaeological Star Enclosing Open Tome
  lorehold: `<svg class="campus-crest" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2.4 14.7 6.3 19.3 5.2 18.2 9.8 21.6 12 18.2 14.2 19.3 18.8 14.7 17.7 12 21.6 9.3 17.7 4.7 18.8 5.8 14.2 2.4 12 5.8 9.8 4.7 5.2 9.3 6.3"/><path d="M8.4 10.2c1.2-.5 2.5-.3 3.6.5 1.1-.8 2.4-1 3.6-.5v4.6c-1.2-.5-2.5-.3-3.6.5-1.1-.8-2.4-1-3.6-.5Z"/><path d="M12 10.7v4.6"/></svg>`,
};

// Build Row 1: Global Overview + 6 Equal Peer Campuses (with authentic college crest SVGs!)
CAMPUSES.forEach((campus, idx) => {
  if (idx === 1) {
    const div = document.createElement('span');
    div.className = 'strip-divider';
    div.setAttribute('aria-hidden', 'true');
    campusStrip.appendChild(div);
  }
  const label = COMPACT_CAMPUS_LABELS[campus.id] || campus.shortName;
  const crestSvg = CAMPUS_CREST_SVGS[campus.id] || '';
  const btn = document.createElement('button');
  btn.className = 'stop-btn campus-btn' + (campus.id === 'all' ? ' is-active' : '');
  btn.style.setProperty('--crest-col', campus.color);
  btn.innerHTML = `<span class="crest-wrap">${crestSvg}</span><span>${label}</span>`;
  btn.addEventListener('click', () => {
    stopTour();
    selectCampus(campus.id, campus.id !== 'all');
  });
  campusStrip.appendChild(btn);
  campusButtons.set(campus.id, btn);

  if (campus.showOverviewPin) {
    const pin = document.createElement('button');
    pin.className = 'poi-pin is-campus-pin';
    pin.style.setProperty('--crest-col', campus.color);
    pin.style.setProperty('--pin-col', campus.color);
    pin.innerHTML = `<span class="crest-wrap is-pin">${crestSvg}</span><span class="pin-sep" aria-hidden="true"></span><span class="pin-label">${campus.shortName}</span>`;
    pin.addEventListener('click', () => {
      stopTour();
      selectCampus(campus.id, true);
    });
    markersLayer.appendChild(pin);
    campusPinMap.set(campus.id, pin);
  }
});

// Pre-create Landmark 3D Pins (shown only when their parent campus is active!)
LANDMARKS.forEach((lm) => {
  const campus = CAMPUSES.find((c) => c.id === lm.campusId);
  const pin = document.createElement('button');
  pin.className = 'poi-pin is-hidden';
  pin.style.setProperty('--pin-col', campus?.color || '#c9a66b');
  pin.innerHTML = `<span class="poi-diamond" aria-hidden="true"></span><span class="pin-label">${lm.shortName}</span>`;
  pin.addEventListener('click', () => {
    stopTour();
    selectLandmark(lm.id, true);
  });
  markersLayer.appendChild(pin);
  landmarkPinMap.set(lm.id, pin);
});

function renderLandmarkStrip(campusId) {
  landmarkStrip.innerHTML = '';
  if (campusId === 'all') {
    landmarkStrip.classList.add('is-hidden');
    return;
  }
  const items = LANDMARKS.filter((l) => l.campusId === campusId);

  const ovBtn = document.createElement('button');
  ovBtn.className = 'stop-btn landmark-btn' + (activeLandmarkId === null ? ' is-active' : '');
  ovBtn.textContent = '总览';
  ovBtn.addEventListener('click', () => {
    stopTour();
    selectCampus(campusId, true);
  });
  landmarkStrip.appendChild(ovBtn);

  items.forEach((lm) => {
    const btn = document.createElement('button');
    btn.className = 'stop-btn landmark-btn' + (activeLandmarkId === lm.id ? ' is-active' : '');
    btn.textContent = lm.shortName;
    btn.addEventListener('click', () => {
      stopTour();
      selectLandmark(lm.id, true);
    });
    landmarkStrip.appendChild(btn);
  });

  landmarkStrip.classList.remove('is-hidden');
}

function showStoryCard(item) {
  cardEn.textContent = item.en;
  cardTitle.textContent = item.title;
  cardDesc.textContent = item.desc;
  cardNote.textContent = item.note;
  storyCard.classList.remove('is-hidden');
}

function selectCampus(campusId, openCard = true) {
  const campus = CAMPUSES.find((c) => c.id === campusId) || CAMPUSES[0];
  activeCampusId = campus.id;
  activeLandmarkId = null;

  campusButtons.forEach((b, id) => b.classList.toggle('is-active', id === activeCampusId));
  campusPinMap.forEach((el, id) => el.classList.toggle('is-active', id === activeCampusId));
  landmarkPinMap.forEach((el) => el.classList.remove('is-active'));

  renderLandmarkStrip(activeCampusId);
  flyToAnchor(campus.anchorId);

  if (openCard && campus.id !== 'all') {
    showStoryCard(campus);
  } else {
    storyCard.classList.add('is-hidden');
  }
}

function selectLandmark(landmarkId, openCard = true) {
  const lm = LANDMARKS.find((l) => l.id === landmarkId);
  if (!lm) return;

  activeCampusId = lm.campusId;
  activeLandmarkId = lm.id;

  campusButtons.forEach((b, id) => b.classList.toggle('is-active', id === activeCampusId));
  landmarkPinMap.forEach((el, id) => el.classList.toggle('is-active', id === activeLandmarkId));

  renderLandmarkStrip(activeCampusId);
  flyToAnchor(lm.id);
  if (openCard) showStoryCard(lm);
}

function stepLandmark(delta) {
  if (!activeLandmarkId) {
    const first =
      activeCampusId === 'all'
        ? LANDMARKS[0]
        : LANDMARKS.find((l) => l.campusId === activeCampusId) || LANDMARKS[0];
    selectLandmark(first.id, true);
    return;
  }
  const idx = LANDMARKS.findIndex((l) => l.id === activeLandmarkId);
  const nextIdx = (idx + delta + LANDMARKS.length) % LANDMARKS.length;
  selectLandmark(LANDMARKS[nextIdx].id, true);
}

function flyToAnchor(anchorId, duration = 1.75) {
  const anchor = anchors.get(anchorId);
  if (!anchor) return;

  flight.active = true;
  flight.elapsed = 0;
  flight.duration = duration;
  flight.startPos.copy(camera.position);
  flight.endPos.copy(anchor.cam);
  flight.startTarget.copy(controls.target);
  flight.endTarget.copy(anchor.poi);
}

controls.addEventListener('start', () => {
  flight.active = false;
  if (isTouring) stopTour();
});

// ---------------------------------------------------------------------------
// Single-Icon Mood Cycling (Dawn / Dusk / Starlight)
// ---------------------------------------------------------------------------
const MOOD_ORDER = ['dawn', 'dusk', 'starlight'];
const MOOD_LABELS = { dawn: '晨曦', dusk: '暮金', starlight: '星夜' };
let activeMoodKey = 'dusk';

function setMood(moodKey) {
  const target = MOODS[moodKey];
  if (!target) return;
  activeMoodKey = moodKey;
  document.body.dataset.mood = moodKey;
  if (btnMood) {
    btnMood.dataset.mood = moodKey;
    const label = MOOD_LABELS[moodKey] || moodKey;
    btnMood.setAttribute('aria-label', `切换光线：${label}`);
    btnMood.title = `当前：${label}（点击切换早/暮/夜）`;
  }

  moodLerp.active = true;
  moodLerp.target = target;
  moodLerp.skyTop.set(target.skyTop);
  moodLerp.skyMid.set(target.skyMid);
  moodLerp.skyHorizon.set(target.skyHorizon);
  moodLerp.cloudColor.set(target.cloudColor);
  moodLerp.cloudLit.set(target.cloudLit);
  moodLerp.fogColor.set(target.fogColor);
  moodLerp.sunColor.set(target.sunColor);
  moodLerp.hemiSky.set(target.hemiSky);
  moodLerp.hemiGround.set(target.hemiGround);
  moodLerp.inkColor.set(target.inkColor);
  moodLerp.waterDeep.set(target.waterDeep);
  moodLerp.waterMid.set(target.waterMid);
  moodLerp.waterShallow.set(target.waterShallow);
  moodLerp.waterSunTint.set(target.waterSunTint);
  moodLerp.sunPos.set(...target.sunPos);
}

if (btnMood) {
  btnMood.addEventListener('click', () => {
    const nextIdx = (MOOD_ORDER.indexOf(activeMoodKey) + 1) % MOOD_ORDER.length;
    setMood(MOOD_ORDER[nextIdx]);
  });
}

// ---------------------------------------------------------------------------
// Guided Tour & Keyboard Shortcuts
// ---------------------------------------------------------------------------
function toggleTour() {
  isTouring = !isTouring;
  btnTour.setAttribute('aria-pressed', String(isTouring));
  if (isTouring) {
    tourTimer = 0;
    stepLandmark(1);
  }
}

function stopTour() {
  if (!isTouring) return;
  isTouring = false;
  btnTour.setAttribute('aria-pressed', 'false');
}

btnTour.addEventListener('click', toggleTour);
btnCloseCard.addEventListener('click', () => storyCard.classList.add('is-hidden'));
btnPrev.addEventListener('click', () => {
  stopTour();
  stepLandmark(-1);
});
btnNext.addEventListener('click', () => {
  stopTour();
  stepLandmark(1);
});

function toggleZen() {
  const on = document.body.classList.toggle('is-zen');
  if (btnZen) btnZen.setAttribute('aria-pressed', String(on));
}

if (btnZen) btnZen.addEventListener('click', toggleZen);
if (btnExitZen) btnExitZen.addEventListener('click', toggleZen);

window.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') {
    stopTour();
    stepLandmark(1);
  } else if (e.key === 'ArrowLeft') {
    stopTour();
    stepLandmark(-1);
  } else if (e.key === 'h' || e.key === 'H') {
    toggleZen();
  } else if (e.key === 'Escape') {
    if (document.body.classList.contains('is-zen')) {
      toggleZen();
      return;
    }
    stopTour();
    selectCampus('all', false);
  }
});

// ---------------------------------------------------------------------------
// Silent Local Blender .glb Drag & Drop Preview
// ---------------------------------------------------------------------------
function loadLocalFile(file) {
  if (!file) return;
  loadCampusGLB(URL.createObjectURL(file), `本地预览 · ${file.name}`, false);
}

let dragDepth = 0;
window.addEventListener('dragenter', (e) => {
  e.preventDefault();
  dragDepth++;
  dropOverlay.classList.add('is-visible');
});
window.addEventListener('dragover', (e) => e.preventDefault());
window.addEventListener('dragleave', (e) => {
  e.preventDefault();
  dragDepth = Math.max(0, dragDepth - 1);
  if (dragDepth === 0) dropOverlay.classList.remove('is-visible');
});
window.addEventListener('drop', (e) => {
  e.preventDefault();
  dragDepth = 0;
  dropOverlay.classList.remove('is-visible');
  const file = [...(e.dataTransfer?.files || [])].find((f) => /\.(glb|gltf)$/i.test(f.name));
  if (file) loadLocalFile(file);
});

// ---------------------------------------------------------------------------
// Smart Context-Aware 3D Pin Projection (Overview = 6 Peer Campuses; In-Campus = Landmarks!)
// ---------------------------------------------------------------------------
const projVec = new THREE.Vector3();

function projectPin(el, anchor, liftY) {
  const w = window.innerWidth;
  const h = window.innerHeight;
  projVec.copy(anchor.poi);
  projVec.y += liftY;
  projVec.project(camera);

  const visible = projVec.z >= -1 && projVec.z <= 1;
  const x = (projVec.x * 0.5 + 0.5) * w;
  const y = (-projVec.y * 0.5 + 0.5) * h;
  const inBounds = x > 44 && x < w - 44 && y > 76 && y < h - 122;

  if (visible && inBounds) {
    el.classList.remove('is-hidden');
    el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -50%)`;
  } else {
    el.classList.add('is-hidden');
  }
}

function updatePins() {
  const showOverview = activeCampusId === 'all';
  for (const c of CAMPUSES) {
    if (!c.showOverviewPin) continue;
    const pin = campusPinMap.get(c.id);
    const anchor = anchors.get(c.anchorId);
    if (!pin || !anchor) continue;
    if (showOverview) {
      projectPin(pin, anchor, c.id === 'central' ? 22.0 : 18.0);
    } else {
      pin.classList.add('is-hidden');
    }
  }
  for (const lm of LANDMARKS) {
    const pin = landmarkPinMap.get(lm.id);
    const anchor = anchors.get(lm.id);
    if (!pin || !anchor) continue;
    if (!showOverview && lm.campusId === activeCampusId) {
      projectPin(pin, anchor, 9.5);
    } else {
      pin.classList.add('is-hidden');
    }
  }
}

// ---------------------------------------------------------------------------
// Resize Handling
// ---------------------------------------------------------------------------
window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.fov = getDioramaFov(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);

  normalDepthTarget.dispose();
  normalDepthTarget = createNormalDepthTarget();
  outlinePass.uniforms.tNormal.value = normalDepthTarget.texture;
  outlinePass.uniforms.tDepth.value = normalDepthTarget.depthTexture;
  outlinePass.uniforms.uResolution.value.set(normalDepthTarget.width, normalDepthTarget.height);
  outlinePass.uniforms.uPixelRatio.value = Math.min(window.devicePixelRatio, 2);
});

// ---------------------------------------------------------------------------
// Animation Loop
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();

function easeInOutCubic(t) {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

function renderNormalDepthPass() {
  for (const obj of excludeFromOutline) obj.visible = false;
  const prevOverride = scene.overrideMaterial;
  const prevBg = scene.background;
  scene.overrideMaterial = normalOverrideMat;
  scene.background = null;

  renderer.setRenderTarget(normalDepthTarget);
  renderer.clear();
  renderer.render(scene, camera);
  renderer.setRenderTarget(null);

  scene.overrideMaterial = prevOverride;
  scene.background = prevBg;
  for (const obj of excludeFromOutline) obj.visible = true;
}

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const elapsed = clock.elapsedTime;
  shaderTime.value = elapsed;

  if (flight.active) {
    flight.elapsed += dt;
    const t = Math.min(1, flight.elapsed / flight.duration);
    const e = easeInOutCubic(t);
    camera.position.lerpVectors(flight.startPos, flight.endPos, e);
    controls.target.lerpVectors(flight.startTarget, flight.endTarget, e);
    if (t >= 1) flight.active = false;
  }

  if (isTouring && !flight.active) {
    tourTimer += dt;
    if (tourTimer > 6.5) {
      tourTimer = 0;
      stepLandmark(1);
    }
  }

  if (moodLerp.active) {
    const k = Math.min(1, dt * 2.8);
    const t = moodLerp.target;
    skyUniforms.uTop.value.lerp(moodLerp.skyTop, k);
    skyUniforms.uMid.value.lerp(moodLerp.skyMid, k);
    skyUniforms.uHorizon.value.lerp(moodLerp.skyHorizon, k);
    skyUniforms.uCloudColor.value.lerp(moodLerp.cloudColor, k);
    skyUniforms.uCloudLit.value.lerp(moodLerp.cloudLit, k);
    skyUniforms.uStarAlpha.value = THREE.MathUtils.lerp(skyUniforms.uStarAlpha.value, t.starAlpha, k);
    scene.background.lerp(moodLerp.skyHorizon, k);
    scene.fog.color.lerp(moodLerp.fogColor, k);
    scene.fog.near = THREE.MathUtils.lerp(scene.fog.near, t.fogNear, k);
    scene.fog.far = THREE.MathUtils.lerp(scene.fog.far, t.fogFar, k);
    sunLight.color.lerp(moodLerp.sunColor, k);
    sunLight.intensity = THREE.MathUtils.lerp(sunLight.intensity, t.sunIntensity, k);
    sunLight.position.lerp(moodLerp.sunPos, k);
    skyUniforms.uSunDir.value.copy(sunLight.position).normalize();
    hemiLight.color.lerp(moodLerp.hemiSky, k);
    hemiLight.groundColor.lerp(moodLerp.hemiGround, k);
    hemiLight.intensity = THREE.MathUtils.lerp(hemiLight.intensity, t.hemiIntensity, k);
    bloomPass.strength = THREE.MathUtils.lerp(bloomPass.strength, t.bloomStrength, k);
    bloomPass.threshold = THREE.MathUtils.lerp(bloomPass.threshold, t.bloomThreshold, k);
    renderer.toneMappingExposure = THREE.MathUtils.lerp(renderer.toneMappingExposure, t.exposure, k);
    outlinePass.uniforms.uInkColor.value.lerp(moodLerp.inkColor, k);
    outlinePass.uniforms.uInkOpacity.value = THREE.MathUtils.lerp(
      outlinePass.uniforms.uInkOpacity.value,
      t.inkOpacity,
      k,
    );
    for (const wm of waterMaterials) {
      wm.uniforms.uDeep.value.lerp(moodLerp.waterDeep, k);
      wm.uniforms.uMid.value.lerp(moodLerp.waterMid, k);
      wm.uniforms.uShallow.value.lerp(moodLerp.waterShallow, k);
      wm.uniforms.uSunTint.value.lerp(moodLerp.waterSunTint, k);
      wm.uniforms.uHorizon.value.lerp(moodLerp.fogColor, k);
    }
    for (const m of emissiveMats) {
      const base = m.userData.baseEmissive ?? 0.72;
      const cap = m.userData.maxEmissive ?? 1.5;
      m.emissiveIntensity = THREE.MathUtils.lerp(m.emissiveIntensity, Math.min(cap, base * t.emissiveBoost), k);
    }
  }

  for (const n of floatNodes) {
    n.obj.position.y = n.baseY + Math.sin(elapsed * n.speed + n.phase) * n.amp;
  }
  for (const s of spinNodes) {
    s.obj.rotation.y += dt * s.speedY;
    s.obj.rotation.x += dt * s.speedX;
  }

  controls.update();
  enforceCameraBounds();
  skyDome.position.copy(camera.position);
  updatePins();
  renderNormalDepthPass();
  composer.render();
}

loadCampusGLB('./assets/strixhaven_campus.glb?v=dark47', 'Blender 六区完整校园 · 阶梯台地/石板大道/海湾群山全实装', true);
animate();
