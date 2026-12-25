// do limits on ball joints work in this Rapier? node test/death/joint.mjs
import R from '@dimforge/rapier3d-compat'; await R.init();
for (const lim of [0, 1]) { const w = new R.World({ x: 0, y: -9.81, z: 0 }); w.timestep = 1 / 60; const a = w.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(0, 3, 0)), b = w.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(0, 3.5, .02)); w.createCollider(R.ColliderDesc.capsule(.2, .05).setMass(5), b);
  const j = w.createImpulseJoint(R.JointData.spherical({ x: 0, y: 0, z: 0 }, { x: 0, y: -.5, z: 0 }), a, b, true); if (lim) { j.rawSet.jointSetLimits(j.handle, 3, -.4, .9); j.rawSet.jointSetLimits(j.handle, 4, -.5, .5); j.rawSet.jointSetLimits(j.handle, 5, -.35, .35); }
  for (let i = 0; i < 300; i++) w.step(); const q = b.rotation(); console.log(lim ? 'limits' : 'free', 'pitch', (2 * Math.atan2(q.x, q.w)).toFixed(2), 'sleep', b.isSleeping()); }
