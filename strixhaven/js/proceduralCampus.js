import * as THREE from 'three';

/**
 * Minimalist procedural fallback twin of the Blender Central Campus scene.
 * Used only if assets/central_campus.glb is not yet exported or fails to load.
 */
function paintGradient(geometry, botHex, topHex) {
  geometry.computeBoundingBox();
  const bb = geometry.boundingBox;
  const span = Math.max(bb.max.y - bb.min.y, 1e-4);
  const pos = geometry.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const cBot = new THREE.Color(botHex);
  const cTop = new THREE.Color(topHex);
  const tmp = new THREE.Color();

  for (let i = 0; i < pos.count; i++) {
    const t = Math.min(1, Math.max(0, (pos.getY(i) - bb.min.y) / span));
    tmp.copy(cBot).lerp(cTop, t);
    colors[i * 3] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  return geometry;
}

export function buildProceduralCampus() {
  const root = new THREE.Group();
  root.name = 'Procedural_Strixhaven_Central';

  const vcMat = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.84,
    metalness: 0.02,
    flatShading: true,
  });

  const goldGlowMat = new THREE.MeshStandardMaterial({
    color: '#ffdf92',
    emissive: '#ffbe4f',
    emissiveIntensity: 1.5,
    roughness: 0.25,
  });

  const blueGlowMat = new THREE.MeshStandardMaterial({
    color: '#bde9ff',
    emissive: '#76ceff',
    emissiveIntensity: 1.4,
    roughness: 0.2,
  });

  const addMesh = (name, geo, bot, top, pos = [0, 0, 0], rot = [0, 0, 0], mat = vcMat) => {
    if (mat === vcMat) paintGradient(geo, bot, top);
    const m = new THREE.Mesh(geo, mat);
    m.name = name;
    m.position.set(...pos);
    m.rotation.set(...rot);
    m.castShadow = true;
    m.receiveShadow = true;
    root.add(m);
    return m;
  };

  // Terrain plateau
  const terrainGeo = new THREE.CylinderGeometry(70, 74, 2.2, 48);
  addMesh('Campus_Terrain', terrainGeo, '#7ba882', '#a8cf9e', [0, -0.75, 0]);
  addMesh('Central_Plaza', new THREE.CylinderGeometry(14.5, 14.8, 0.3, 40), '#cfc2ae', '#f4ecde', [0, 0.4, 0]);

  // Biblioplex core
  addMesh('Biblioplex_Plinth', new THREE.CylinderGeometry(10.8, 11.4, 1.2, 32), '#d5c9b6', '#f8f4ec', [0, 1.0, 0]);
  addMesh('Biblioplex_Rotunda', new THREE.CylinderGeometry(7.6, 7.8, 5.2, 32), '#dcd3c4', '#f8f4ec', [0, 4.1, 0]);
  addMesh('Biblioplex_Cornice', new THREE.CylinderGeometry(8.9, 8.9, 0.55, 32), '#c99742', '#f4d284', [0, 6.9, 0]);
  addMesh('Biblioplex_Dome', new THREE.SphereGeometry(5.6, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), '#3b5068', '#5a738e', [0, 9.6, 0]);
  addMesh('Biblioplex_Drum', new THREE.CylinderGeometry(5.5, 5.8, 2.8, 24), '#dcd3c4', '#f8f4ec', [0, 8.2, 0]);

  // Snarl & Rings
  addMesh('SPIN_Snarl_Core', new THREE.IcosahedronGeometry(1.05, 1), '#fff', '#fff', [0, 15.6, 0], [0, 0, 0], goldGlowMat);
  addMesh('SPIN_Snarl_Ring_1', new THREE.TorusGeometry(2.0, 0.08, 8, 32), '#c99742', '#f4d284', [0, 15.6, 0], [0.5, 0.2, 0]);
  addMesh('SPIN_Snarl_Ring_2', new THREE.TorusGeometry(2.5, 0.06, 8, 32), '#c99742', '#f4d284', [0, 15.6, 0], [-0.4, 0.7, 0.3]);

  // The Dawnbow floating star-arch
  const stones = 15;
  for (let i = 0; i < stones; i++) {
    const t = i / (stones - 1);
    const ang = Math.PI * (1 - t);
    const x = Math.cos(ang) * 23;
    const z = Math.cos(ang) * 6.5;
    const y = 2.0 + Math.sin(ang) * 23.5;
    const sc = 1 - 0.3 * Math.sin(ang);
    addMesh(
      `FLOAT_Dawnbow_${i + 1}`,
      new THREE.BoxGeometry(2.0 * sc, 3.2 * sc, 1.4 * sc),
      '#cfc2ae',
      '#f8f4ec',
      [x, y, z],
      [0, -0.26, ang - Math.PI * 0.5],
    );
  }

  // Archway Commons
  addMesh('Archway_Terrace', new THREE.CylinderGeometry(7.2, 7.6, 0.5, 28), '#cfc2ae', '#f2eadc', [0, 0.55, 21.5]);
  const pond = new THREE.Mesh(
    new THREE.CircleGeometry(6.2, 32),
    new THREE.MeshStandardMaterial({ color: '#83cedb', roughness: 0.16, metalness: 0.05 }),
  );
  pond.name = 'Archway_Pond_Water';
  pond.rotation.x = -Math.PI * 0.5;
  pond.position.set(6.0, 0.42, 17.5);
  root.add(pond);

  // Strixhaven Stadium
  const stadium = new THREE.Mesh(
    paintGradient(new THREE.TorusGeometry(8.5, 2.0, 8, 32), '#cfc2ae', '#f8f4ec'),
    vcMat,
  );
  stadium.rotation.x = Math.PI * 0.5;
  stadium.scale.set(1.25, 0.88, 1.35);
  stadium.position.set(25.5, 2.0, -4.5);
  root.add(stadium);
  for (const [idx, [ox, oz]] of [[-5, 1.8], [-5, -1.8], [5, 1.8], [5, -1.8]].entries()) {
    addMesh(`FLOAT_Stadium_Pylon_${idx + 1}`, new THREE.CylinderGeometry(0.3, 0.55, 4.2, 8), '#dcd3c4', '#f8f4ec', [25.5 + ox, 3.5, -4.5 + oz]);
    addMesh(`FLOAT_Stadium_Orb_${idx + 1}`, new THREE.IcosahedronGeometry(0.45, 0), '#fff', '#fff', [25.5 + ox, 6.2, -4.5 + oz], [0, 0, 0], blueGlowMat);
  }

  // Firejolt Cafe & Bow's End Tavern
  addMesh('Firejolt_Body', new THREE.CylinderGeometry(2.9, 3.1, 3.0, 12), '#dcd3c4', '#f8f4ec', [-12.5, 1.8, 13.5]);
  addMesh('Firejolt_Roof', new THREE.ConeGeometry(3.8, 2.2, 12), '#c46c52', '#e89778', [-12.5, 4.4, 13.5]);

  addMesh('BowsEnd_Hall', new THREE.BoxGeometry(6.4, 3.2, 4.2), '#cfc2ae', '#f8f4ec', [-21.5, 1.9, -9.5], [0, -0.35, 0]);
  addMesh('BowsEnd_Roof', new THREE.ConeGeometry(4.4, 2.4, 4), '#3b5068', '#5a738e', [-21.5, 4.7, -9.5], [0, Math.PI * 0.25 - 0.35, 0]);

  // 5 radial torch spokes
  for (let r = 0; r < 5; r++) {
    const ang = ((90 + r * 72) * Math.PI) / 180;
    for (const d of [20, 32, 44]) {
      const tx = Math.cos(ang) * d;
      const tz = -Math.sin(ang) * d;
      if (Math.hypot(tx - 25.5, tz + 4.5) < 11.5) continue;
      addMesh(`Torch_${r}_${d}`, new THREE.CylinderGeometry(0.45, 0.72, 5.2, 8), '#cfc2ae', '#f8f4ec', [tx, 2.9, tz]);
      addMesh(`FLOAT_Flame_${r}_${d}`, new THREE.ConeGeometry(0.45, 1.3, 6), '#fff', '#fff', [tx, 6.2, tz], [0, 0, 0], goldGlowMat);
    }
  }

  // Drifting clouds
  for (const [i, [cx, cy, cz]] of [[-28, 18, 20], [26, 19, 22], [34, 21, -18], [-32, 18.5, -22]].entries()) {
    addMesh(`FLOAT_Cloud_${i + 1}`, new THREE.IcosahedronGeometry(3.2, 1), '#e5eef7', '#ffffff', [cx, cy, cz]);
  }

  return root;
}
