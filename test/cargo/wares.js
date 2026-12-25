const errs=[]; const ce=console.error; console.error=(...a)=>{ errs.push(a.map(x=>x?.stack?.split('\n').slice(0,3).join(' < ')||String(x)).join(' ').slice(0,300)); };
const G=P.G, o={}, ids=['bell','jelly','storm','egg','watcher','mirror','lead','rockets'], me=G.me.pos, r=v=>Math.round(v*1000)/1000;
const gy=(x,z)=>G.height(x+G.origin.x,z+G.origin.z);
const line0=me.z; G.me.pos.z+=25; await wait(1200); const line=async(state,name)=>{ const es=ids.map((id,i)=>{ const x=me.x+(3.5-i)*(i<4?1.2:1.1), z=me.z+4+(i%2)*.7; return P.spawn('cargo_'+id,{pos:[x,gy(x,z)+.6,z],state:{...state}}); });
  // frozen for the picture so nothing topples or hops out of line
  for(const e of es) e.body.setRotation({x:0,y:1,z:0,w:0},true); steps(60); for(const e of es){ e.body?.setLinvel({x:0,y:0,z:0},true); } G.me.yaw=0; G.me.pitch=.27; await wait(900); await shot(name); return es; };
let es=await line({},'fresh'); es.forEach(e=>P.remove(e)); es=await line({dmg:.95},'broken'); es.forEach(e=>P.remove(e));
const x=me.x+3, z=me.z+7, mk=(id,dy=.6,dx=0,state={})=>P.spawn('cargo_'+id,{pos:[x+dx,gy(x+dx,z)+dy,z],state});
// egg: a minute of growth
let e=mk('egg'); steps(60*60); o.egg={growAfter60s:e.state.grow, dmg:r(e.state.dmg)}; e.body.applyImpulse({x:0,y:32*.8,z:0},true); steps(5); o.egg.stir=r(e.stir); P.remove(e);
// storm riding in a car
const car=G.spawnCar('muckle',{pos:[x+8,gy(x+8,z)+1,z],wear:.1}); steps(200); const bat=car.rt.slots.battery; bat.state.charge=.3; const cp=car.p||car.body.translation();
e=P.spawn('cargo_storm',{pos:[cp.x,cp.y+1.6,cp.z-1.2]}); steps(90); const ride=G.cargo.onBoard(car).map(q=>q.kind); const b0=bat.state.charge, z0=e.state.zap;
for(let i=0;i<12;i++){ e.body.applyImpulse({x:0,y:24*2,z:0},true); steps(60); } o.storm={ride, mad:r(e.mad), strikes:e.state.zap-z0, charge:[r(b0),r(bat.state.charge)], dmg:r(e.state.dmg)}; P.remove(e); P.remove(car);
// watcher: seen (looking at it) then unseen (looking away)
G.me.yaw=0; G.me.pitch=.2; e=P.spawn('cargo_watcher',{pos:[me.x,gy(me.x,me.z+8)+.4,me.z+8]}); await wait(300); const dist=()=>r(Math.hypot(e.p.x-me.x,e.p.z-me.z));
steps(30); const a=dist(); steps(360); const b=dist(); G.me.yaw=Math.PI; await wait(400); steps(480); const c=dist(); o.watcher={seen:[a,b],unseen:[b,c],dmg:r(e.state.dmg)}; G.me.yaw=0; P.remove(e);
// rockets
e=mk('rockets'); steps(120); const seen=[e.state.left]; for(let i=0;i<5;i++){ e.body.applyImpulse({x:0,y:28*5,z:0},true); steps(150); seen.push(e.state.left); } o.rockets={left:seen,worth:r(e.state.left/9),dmg:r(e.state.dmg)}; await wait(200); P.remove(e);
// jelly: set down, then swung hard without touching anything
e=mk('jelly',.25); steps(120); const sw=A=>{ const d0=e.state.dmg; for(let i=0;i<240;i++){ e.body.setTranslation({x:x+A/8*-Math.cos(i*8/60),y:gy(x,z)+3,z},true); e.body.setLinvel({x:A*Math.sin(i*8/60),y:.16,z:0},true); steps(1); } return r(e.state.dmg-d0); }; o.jelly={gentle:sw(.5),hard:sw(2)}; await wait(200); P.remove(e);
for(const id of ['bell','mirror','lead']){ e=mk(id); steps(180); const d=r(e.state.dmg); e.body.applyImpulse({x:0,y:e.def.mass*3,z:0},true); steps(180); o[id]={rest:d,afterThrow:r(e.state.dmg),mass:e.def.mass}; await wait(150); P.remove(e); }
console.error=ce; o.errs=errs.slice(0,6); return o;
