import * as THREE from 'three';

// Trackpad navigation from the Barcelona room viewer, adapted for a Y-up scene.
export function bindWalk(camera, canvas, active, redraw) {
  const up = new THREE.Vector3(0, 1, 0);
  let dragging = false;
  const dragRay = new THREE.Vector3();
  const forward = new THREE.Vector3(),
    right = new THREE.Vector3(),
    move = new THREE.Vector3();
  function direction() {
    camera.getWorldDirection(forward);
    return forward;
  }
  function translate(front, side, vertical = 0) {
    direction();
    forward.addScaledVector(up, -forward.dot(up)).normalize();
    right.crossVectors(forward, up).normalize();
    move
      .copy(forward)
      .multiplyScalar(front)
      .addScaledVector(right, side)
      .addScaledVector(up, vertical * 3);
    camera.position.add(move);
    redraw();
  }
  canvas.addEventListener('pointerdown', (event) => {
    if (!active() || event.button !== 0) return;
    dragging = true;
    const rect = canvas.getBoundingClientRect();
    dragRay
      .set(
        ((event.clientX - rect.left) / rect.width) * 2 - 1,
        1 - ((event.clientY - rect.top) / rect.height) * 2,
        0.5,
      )
      .unproject(camera)
      .sub(camera.position)
      .normalize();
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', (event) => {
    if (!dragging) return;
    const rect = canvas.getBoundingClientRect();
    const targetX = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    const targetY = 1 - ((event.clientY - rect.top) / rect.height) * 2;
    const view = direction().clone();
    // Solve for upright yaw and pitch that project the grabbed ray at the pointer.
    const projected = new THREE.Vector3();
    function project(yaw, pitch) {
      const candidate = view.clone().applyAxisAngle(up, yaw);
      const axis = new THREE.Vector3().crossVectors(candidate, up).normalize();
      candidate.applyAxisAngle(axis, pitch);
      if (Math.abs(candidate.dot(up)) > 0.999) return null;
      camera.up.copy(up);
      camera.lookAt(camera.position.clone().add(candidate));
      camera.updateMatrixWorld();
      projected.copy(camera.position).add(dragRay).project(camera);
      return { x: projected.x, y: projected.y, z: projected.z };
    }
    let yaw = 0,
      pitch = 0;
    for (let i = 0; i < 10; i++) {
      const base = project(yaw, pitch);
      if (!base || base.z > 1) break;
      const ex = targetX - base.x,
        ey = targetY - base.y;
      if (Math.abs(ex) + Math.abs(ey) < 0.00001) break;
      const h = 0.0001,
        a = project(yaw + h, pitch),
        b = project(yaw, pitch + h);
      if (!a || !b) break;
      const j00 = (a.x - base.x) / h,
        j10 = (a.y - base.y) / h;
      const j01 = (b.x - base.x) / h,
        j11 = (b.y - base.y) / h;
      const det = j00 * j11 - j01 * j10;
      if (Math.abs(det) < 0.000001) break;
      yaw += THREE.MathUtils.clamp((ex * j11 - ey * j01) / det, -0.3, 0.3);
      pitch += THREE.MathUtils.clamp((ey * j00 - ex * j10) / det, -0.3, 0.3);
    }
    if (!project(yaw, pitch)) project(0, 0);
    redraw();
  });
  for (const name of ['pointerup', 'pointercancel', 'lostpointercapture'])
    canvas.addEventListener(name, () => {
      dragging = false;
    });
  canvas.addEventListener(
    'wheel',
    (event) => {
      if (!active() || event.metaKey || event.altKey) return;
      event.preventDefault();
      // Some browsers report Shift + vertical scroll on the horizontal axis.
      const clamp = (value) => Math.max(-80, Math.min(80, value));
      const verticalScroll =
        event.shiftKey && !event.ctrlKey && Math.abs(event.deltaY) < Math.abs(event.deltaX)
          ? event.deltaX
          : event.deltaY;
      if (event.ctrlKey) translate(0, 0, clamp(verticalScroll) * 0.004);
      else if (event.shiftKey) translate(0, 0, -clamp(verticalScroll) * 0.004);
      else translate(-clamp(event.deltaY) * 0.004, clamp(event.deltaX) * 0.004);
    },
    { passive: false },
  );
  const steps = {
    forward: [1, 0, 0],
    back: [-1, 0, 0],
    left: [0, -1, 0],
    right: [0, 1, 0],
    up: [0, 0, 1],
    down: [0, 0, -1],
  };
  const keys = {
    w: 'forward',
    ArrowUp: 'forward',
    s: 'back',
    ArrowDown: 'back',
    a: 'left',
    ArrowLeft: 'left',
    d: 'right',
    ArrowRight: 'right',
    q: 'down',
    e: 'up',
  };
  window.addEventListener('keydown', (event) => {
    if (
      !active() ||
      event.target instanceof HTMLSelectElement ||
      event.metaKey ||
      event.ctrlKey ||
      event.altKey ||
      !keys[event.key]
    )
      return;
    event.preventDefault();
    const [front, side, vertical] = steps[keys[event.key]];
    translate(front * 0.16, side * 0.16, vertical * 0.16);
  });
}
