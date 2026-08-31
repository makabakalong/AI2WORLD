import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import {
  Box,
  CircleCheck,
  CircleDashed,
  createIcons,
  Grid3X3,
  Pause,
  Play,
  RotateCcw,
  Scan,
  ScanLine,
} from "lucide";
import "./styles.css";

const ICONS = {
  Box,
  CircleCheck,
  CircleDashed,
  Grid3X3,
  Pause,
  Play,
  RotateCcw,
  Scan,
  ScanLine,
};

const AXES = ["Tx", "Ty", "Tz", "Rx", "Ry", "Rz"];
const DIRECTIONS = AXES.flatMap((axis) => [`${axis}+`, `${axis}-`]);

const SCENE_COPY = {
  shaft_in_bore: ["圆轴通孔", "沿轴滑动，并可绕轴旋转"],
  shouldered_shaft: ["带挡肩圆轴", "挡肩限制轴向位移，仅保留绕轴旋转"],
  keyed_shaft: ["带键圆轴", "键槽限制绕轴旋转，仅保留轴向滑动"],
  linear_slider: ["方形直线导向", "四个导向面限制侧移和旋转"],
  enclosed_body: ["六向封闭运动件", "六个方向均被几何接触约束"],
};

const state = {
  data: null,
  sceneIndex: 0,
  displayMode: "solid",
  contactsVisible: true,
  autoPlaying: false,
  animation: null,
};

const ui = {
  viewport: document.querySelector("#viewport"),
  sceneList: document.querySelector("#scene-list"),
  sceneSelect: document.querySelector("#scene-select"),
  title: document.querySelector("#scene-title"),
  description: document.querySelector("#scene-description"),
  dof: document.querySelector("#dof-count"),
  allowedAxes: document.querySelector("#allowed-axes"),
  responseList: document.querySelector("#response-list"),
  validationLayers: document.querySelector("#validation-layers"),
  scenePass: document.querySelector("#scene-pass"),
  globalStatus: document.querySelector("#global-status span"),
  probeActions: document.querySelector("#probe-actions"),
  feedback: document.querySelector("#probe-feedback"),
  autoPlay: document.querySelector("#auto-play"),
};

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  alpha: false,
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0xe9edef, 1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
ui.viewport.appendChild(renderer.domElement);

const scene3d = new THREE.Scene();
scene3d.fog = new THREE.Fog(0xe9edef, 5.5, 9);
const camera = new THREE.PerspectiveCamera(36, 1, 0.05, 50);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 2.2;
controls.maxDistance = 8;

scene3d.add(new THREE.HemisphereLight(0xffffff, 0x6c7880, 2.1));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.6);
keyLight.position.set(3, -2, 5);
scene3d.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xffe5bf, 1.2);
fillLight.position.set(-3, 2, 1);
scene3d.add(fillLight);

const grid = new THREE.GridHelper(5, 20, 0xb7c0c7, 0xd5dadd);
grid.position.z = -1.38;
grid.rotation.x = Math.PI / 2;
scene3d.add(grid);

const axesHelper = new THREE.AxesHelper(0.72);
axesHelper.position.set(-1.22, -1.18, -1.18);
scene3d.add(axesHelper);

const content = {
  solid: new THREE.Group(),
  voxel: new THREE.Group(),
  movingSolid: new THREE.Group(),
  movingVoxel: new THREE.Group(),
  contacts: new THREE.Group(),
  mobility: new THREE.Group(),
};
scene3d.add(content.solid, content.voxel, content.contacts, content.mobility);
content.solid.add(content.movingSolid);
content.voxel.add(content.movingVoxel);

function resetCamera() {
  camera.position.set(3.65, -3.9, 2.9);
  controls.target.set(0, 0, 0);
  controls.update();
}

resetCamera();

function disposeObject(object) {
  object.traverse((child) => {
    child.geometry?.dispose();
    if (Array.isArray(child.material)) child.material.forEach((item) => item.dispose());
    else child.material?.dispose();
  });
  object.clear();
}

function primitiveGeometry(primitive) {
  if (primitive.kind === "box") {
    return new THREE.BoxGeometry(...primitive.size);
  }
  if (primitive.kind === "cylinder") {
    const geometry = new THREE.CylinderGeometry(
      primitive.radius,
      primitive.radius,
      primitive.length,
      48,
      1,
      false,
    );
    geometry.rotateX(Math.PI / 2);
    return geometry;
  }
  const shape = new THREE.Shape();
  shape.absarc(0, 0, primitive.outer_radius, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, primitive.inner_radius, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: primitive.length,
    bevelEnabled: false,
    curveSegments: 48,
    steps: 1,
  });
  geometry.translate(0, 0, -primitive.length / 2);
  return geometry;
}

function applyPrimitiveTransform(mesh, primitive) {
  mesh.position.fromArray(primitive.center);
  const r = primitive.rotation;
  const rotation = new THREE.Matrix4().set(
    r[0][0], r[0][1], r[0][2], 0,
    r[1][0], r[1][1], r[1][2], 0,
    r[2][0], r[2][1], r[2][2], 0,
    0, 0, 0, 1,
  );
  mesh.setRotationFromMatrix(rotation);
}

function buildSolidGeometry(sceneData) {
  const baseMaterial = new THREE.MeshStandardMaterial({
    color: 0x3f4852,
    transparent: true,
    opacity: 0.38,
    roughness: 0.72,
    metalness: 0.08,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const movingMaterial = new THREE.MeshStandardMaterial({
    color: 0x18a999,
    roughness: 0.38,
    metalness: 0.18,
  });
  sceneData.geometry.forEach((primitive) => {
    const mesh = new THREE.Mesh(
      primitiveGeometry(primitive),
      primitive.role === "base" ? baseMaterial.clone() : movingMaterial.clone(),
    );
    applyPrimitiveTransform(mesh, primitive);
    if (primitive.role === "moving") content.movingSolid.add(mesh);
    else content.solid.add(mesh);
  });

  const marker = new THREE.Mesh(
    new THREE.SphereGeometry(0.055, 18, 12),
    new THREE.MeshStandardMaterial({ color: 0xf6ae2d, roughness: 0.35 }),
  );
  marker.position.set(0.44, 0.0, 0.38);
  content.movingSolid.add(marker);
}

function buildVoxelGeometry(sceneData) {
  const voxel = sceneData.voxelization;
  const cube = new THREE.BoxGeometry(voxel.pitch * 0.86, voxel.pitch * 0.86, voxel.pitch * 0.86);
  const matrix = new THREE.Matrix4();
  const lower = sceneData.bounds[0];

  const addInstances = (indices, color, opacity, target) => {
    const material = new THREE.MeshStandardMaterial({
      color,
      transparent: opacity < 1,
      opacity,
      roughness: 0.68,
    });
    const mesh = new THREE.InstancedMesh(cube.clone(), material, indices.length);
    indices.forEach((index, instanceIndex) => {
      matrix.makeTranslation(
        lower + (index[0] + 0.5) * voxel.pitch,
        lower + (index[1] + 0.5) * voxel.pitch,
        lower + (index[2] + 0.5) * voxel.pitch,
      );
      mesh.setMatrixAt(instanceIndex, matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
    target.add(mesh);
  };

  addInstances(voxel.base_indices, 0x3f4852, 0.34, content.voxel);
  addInstances(voxel.moving_indices, 0x18a999, 0.92, content.movingVoxel);
}

function buildContacts(sceneData) {
  const pointGeometry = new THREE.SphereGeometry(0.038, 14, 10);
  const pointMaterial = new THREE.MeshBasicMaterial({ color: 0xf25f5c });
  sceneData.constraint_samples.forEach((sample) => {
    const point = new THREE.Vector3(...sample.point);
    const normal = new THREE.Vector3(...sample.normal).normalize();
    const sphere = new THREE.Mesh(pointGeometry, pointMaterial);
    sphere.position.copy(point);
    content.contacts.add(sphere);
    const arrow = new THREE.ArrowHelper(normal, point, 0.18, 0xf6ae2d, 0.055, 0.028);
    content.contacts.add(arrow);
  });
}

function buildMobilityGuides(sceneData) {
  const allowed = sceneData.geometry_probe.allowed_axes;
  allowed.forEach((axisLabel) => {
    const axisIndex = AXES.indexOf(axisLabel);
    if (axisIndex < 3) {
      const direction = new THREE.Vector3();
      direction.setComponent(axisIndex, 1);
      content.mobility.add(new THREE.ArrowHelper(direction, new THREE.Vector3(), 1.25, 0x2fb344, 0.10, 0.055));
      content.mobility.add(new THREE.ArrowHelper(direction.clone().negate(), new THREE.Vector3(), 1.25, 0x2fb344, 0.10, 0.055));
    } else {
      const ring = new THREE.Mesh(
        new THREE.TorusGeometry(0.82, 0.018, 8, 64),
        new THREE.MeshBasicMaterial({ color: 0x2fb344, transparent: true, opacity: 0.82 }),
      );
      if (axisIndex === 3) ring.rotation.y = Math.PI / 2;
      if (axisIndex === 4) ring.rotation.x = Math.PI / 2;
      content.mobility.add(ring);
    }
  });
}

function renderSceneNavigation() {
  ui.sceneList.innerHTML = "";
  ui.sceneSelect.innerHTML = "";
  state.data.scenes.forEach((sceneData, index) => {
    const [name, subtitle] = SCENE_COPY[sceneData.scene_id];
    const button = document.createElement("button");
    button.type = "button";
    button.className = `scene-button${index === state.sceneIndex ? " active" : ""}`;
    button.innerHTML = `
      <span class="scene-index">${String(index + 1).padStart(2, "0")}</span>
      <span class="scene-button-copy"><strong>${name}</strong><span>${subtitle}</span></span>
      <span class="scene-dof">${sceneData.linear_oracle.degrees_of_freedom} DOF</span>`;
    button.addEventListener("click", () => setScene(index));
    ui.sceneList.appendChild(button);

    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = name;
    ui.sceneSelect.appendChild(option);
  });
  ui.sceneSelect.value = String(state.sceneIndex);
}

function renderInspector(sceneData) {
  const [name, description] = SCENE_COPY[sceneData.scene_id];
  const allowed = sceneData.geometry_probe.allowed_axes;
  ui.title.textContent = name;
  ui.description.textContent = description;
  ui.dof.textContent = sceneData.linear_oracle.degrees_of_freedom;
  ui.scenePass.textContent = sceneData.validation_passed ? "多层一致" : "存在差异";
  ui.scenePass.style.color = sceneData.validation_passed ? "var(--allowed)" : "var(--blocked)";
  ui.allowedAxes.innerHTML = allowed.length
    ? allowed.map((axis) => `<span class="axis-chip">${axis}</span>`).join("")
    : '<span class="axis-chip none">全部受限</span>';

  ui.responseList.innerHTML = AXES.map((axis) => {
    const positive = sceneData.geometry_probe.axis_response[`${axis}+`];
    const negative = sceneData.geometry_probe.axis_response[`${axis}-`];
    return `
      <div class="response-row">
        <span class="response-axis">${axis}</span>
        <div class="response-track" title="${axis}+ ${positive.toFixed(2)}">
          <div class="response-fill ${positive >= 0.99 ? "allowed" : ""}" style="width:${positive * 100}%"></div>
        </div>
        <div class="response-track" title="${axis}- ${negative.toFixed(2)}">
          <div class="response-fill ${negative >= 0.99 ? "allowed" : ""}" style="width:${negative * 100}%"></div>
        </div>
      </div>`;
  }).join("");

  const physics = sceneData.mujoco_validation;
  const layers = [
    ["线性约束零空间", sceneData.linear_oracle.allowed_axes.join(", ") || "0 DOF"],
    ["解析几何有限扰动", sceneData.geometry_probe.allowed_axes.join(", ") || "0 DOF"],
    ["32³ 体素重叠", `${sceneData.voxelization.overlap_count} overlap`],
    ["多分辨率鲁棒性", sceneData.resolution_robustness.passed ? "4 / 4" : "失败"],
    ["MuJoCo 接触对照", physics ? physics.allowed_axes.join(", ") : "方形导向场景"],
  ];
  ui.validationLayers.innerHTML = layers.map(([label, detail], index) => `
    <div class="validation-item">
      <i data-lucide="${index === 4 && !physics ? "circle-dashed" : "circle-check"}"></i>
      <span>${label}</span><small>${detail}</small>
    </div>`).join("");
  createIcons({ icons: ICONS });
}

function renderProbeButtons(sceneData) {
  ui.probeActions.innerHTML = DIRECTIONS.map((label) => {
    const value = sceneData.geometry_probe.axis_response[label];
    return `<button type="button" class="probe-button ${value >= 0.99 ? "allowed" : ""}" data-direction="${label}" title="碰撞前可完成 ${(value * 100).toFixed(0)}% 试探">${label}</button>`;
  }).join("");
  ui.probeActions.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => probeDirection(button.dataset.direction));
  });
}

function resetMovingTransform() {
  [content.movingSolid, content.movingVoxel].forEach((group) => {
    group.position.set(0, 0, 0);
    group.rotation.set(0, 0, 0);
  });
}

function cancelAnimation() {
  if (state.animation?.resolve) state.animation.resolve();
  state.animation = null;
  resetMovingTransform();
  document.querySelectorAll(".probe-button.active").forEach((button) => button.classList.remove("active"));
}

function probeDirection(label) {
  cancelAnimation();
  const sceneData = state.data.scenes[state.sceneIndex];
  const response = sceneData.geometry_probe.axis_response[label];
  const allowed = response >= 0.99;
  const button = ui.probeActions.querySelector(`[data-direction="${label}"]`);
  button?.classList.add("active");
  ui.feedback.className = `probe-feedback ${allowed ? "allowed" : "blocked"}`;
  ui.feedback.innerHTML = `
    <span class="feedback-kicker">${label} · 路径响应 ${response.toFixed(2)}</span>
    <strong>${allowed ? "允许：完成试探运动" : "受限：接触后停止"}</strong>`;

  return new Promise((resolve) => {
    state.animation = {
      label,
      response,
      startedAt: performance.now(),
      duration: 1250,
      resolve,
    };
  });
}

function applyProbeFrame(animation, now) {
  const progress = Math.min(1, (now - animation.startedAt) / animation.duration);
  const waveform = Math.sin(progress * Math.PI);
  const axisLabel = animation.label.slice(0, 2);
  const sign = animation.label.endsWith("+") ? 1 : -1;
  const axisIndex = AXES.indexOf(axisLabel);
  const response = animation.response;
  const movingGroups = [content.movingSolid, content.movingVoxel];
  movingGroups.forEach((group) => {
    if (axisIndex < 3) {
      group.position.setComponent(axisIndex, sign * 0.34 * response * waveform);
    } else {
      group.rotation.setComponent(axisIndex - 3, sign * 0.55 * response * waveform);
    }
  });
  if (progress >= 1) {
    const resolve = animation.resolve;
    state.animation = null;
    resetMovingTransform();
    document.querySelectorAll(".probe-button.active").forEach((button) => button.classList.remove("active"));
    resolve?.();
  }
}

async function runAutoPlay() {
  if (state.autoPlaying) {
    state.autoPlaying = false;
    ui.autoPlay.innerHTML = '<i data-lucide="play"></i>';
    createIcons({ icons: ICONS });
    return;
  }
  state.autoPlaying = true;
  ui.autoPlay.innerHTML = '<i data-lucide="pause"></i>';
  createIcons({ icons: ICONS });
  for (const direction of DIRECTIONS) {
    if (!state.autoPlaying) break;
    await probeDirection(direction);
    await new Promise((resolve) => setTimeout(resolve, 120));
  }
  state.autoPlaying = false;
  ui.autoPlay.innerHTML = '<i data-lucide="play"></i>';
  createIcons({ icons: ICONS });
}

function setDisplayMode(mode) {
  state.displayMode = mode;
  content.solid.visible = mode === "solid";
  content.voxel.visible = mode === "voxel";
  document.querySelectorAll("[data-mode]").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === mode);
  });
}

function setScene(index) {
  cancelAnimation();
  state.autoPlaying = false;
  state.sceneIndex = Number(index);
  disposeObject(content.solid);
  disposeObject(content.voxel);
  disposeObject(content.contacts);
  disposeObject(content.mobility);
  content.movingSolid = new THREE.Group();
  content.movingVoxel = new THREE.Group();
  content.solid.add(content.movingSolid);
  content.voxel.add(content.movingVoxel);

  const sceneData = state.data.scenes[state.sceneIndex];
  buildSolidGeometry(sceneData);
  buildVoxelGeometry(sceneData);
  buildContacts(sceneData);
  buildMobilityGuides(sceneData);
  content.contacts.visible = state.contactsVisible;
  setDisplayMode(state.displayMode);
  renderSceneNavigation();
  renderInspector(sceneData);
  renderProbeButtons(sceneData);
  ui.feedback.className = "probe-feedback idle";
  ui.feedback.innerHTML = '<span class="feedback-kicker">当前状态</span><strong>选择一个方向开始试探</strong>';
}

function resizeRenderer() {
  const { clientWidth, clientHeight } = ui.viewport;
  renderer.setSize(clientWidth, clientHeight, false);
  camera.aspect = clientWidth / Math.max(1, clientHeight);
  camera.updateProjectionMatrix();
}

function renderLoop(now) {
  resizeRenderer();
  if (state.animation) applyProbeFrame(state.animation, now);
  controls.update();
  renderer.render(scene3d, camera);
  requestAnimationFrame(renderLoop);
}

async function initialize() {
  const response = await fetch("/scenes.json");
  if (!response.ok) throw new Error(`scene data failed: ${response.status}`);
  state.data = await response.json();
  ui.globalStatus.textContent = state.data.all_passed ? "M0.5 五层验证通过" : "验证存在失败";
  setScene(0);
  createIcons({ icons: ICONS });
}

document.querySelector("#reset-view").addEventListener("click", resetCamera);
document.querySelector("#reset-motion").addEventListener("click", cancelAnimation);
document.querySelector("#auto-play").addEventListener("click", runAutoPlay);
document.querySelector("#toggle-contacts").addEventListener("click", (event) => {
  state.contactsVisible = !state.contactsVisible;
  content.contacts.visible = state.contactsVisible;
  event.currentTarget.classList.toggle("active", state.contactsVisible);
});
document.querySelectorAll("[data-mode]").forEach((button) => {
  button.addEventListener("click", () => setDisplayMode(button.dataset.mode));
});
ui.sceneSelect.addEventListener("change", (event) => setScene(event.target.value));

initialize().catch((error) => {
  console.error(error);
  ui.globalStatus.textContent = "场景载入失败";
});
requestAnimationFrame(renderLoop);
