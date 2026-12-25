// The wipers on every car: does the dirt lie on the whole windscreen, does one stroke take all of it off, do they stop when switched off and when everybody has left.   sh test/places/run.sh $PWD/test/passengers/wipers.js outdir
const o={}, me=G.me, live=async s=>{ for(let i=0;i<s*30;i++){ steps(2); await wait(33); } };
for(const id of Object.keys(G.cars)){ const c=G.spawnCar(id,{pos:[me.pos.x+30,G.height(me.pos.x+30+G.origin.x,me.pos.z+G.origin.z)+.4,me.pos.z],yaw:0,wear:0,fuel:10}); steps(60); P.sit(me,c,0); me.yaw=0; me.pitch=.05; const r=o[id]={}; await live(.5); const vis=()=>{ let f=null; c.mesh.traverse(m=>{ if(m.dirt) f=m; }); return f; };
 let f=vis(); if(!f){ r.glass=false; r.pane=!!(()=>{ let p=null; c.mesh.traverse(m=>{ if(m.name==='windscreen') p=m; }); return p; })(); remove2(c); continue; } c.state.screen={d:.9,k:'dust'}; await live(1.6); const most=()=>+Math.max(...f.dirt).toFixed(2), least=()=>+Math.min(...f.dirt).toFixed(2); r.dirty=[least(),most()]; await shot(id+'_1'); PEPI.act(c,'wipe'); r.on=c.state.wipe; await live(.42); await shot(id+'_2'); await live(1.2); r.after=[least(),most(),c.state.screen.d]; await shot(id+'_3');
 PEPI.act(c,'wipe'); await live(2); r.off=c.state.wipe; c.state.wipe=true; P.stand(me); await live(.3); r.left=c.state.wipe; remove2(c); }
function remove2(c){ if(me.seat) P.stand(me); PEPI.remove(c); }
return o;
