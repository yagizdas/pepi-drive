// Side roads: where they are, whether their ground is even enough to drive, what stands on them, and whether a car gets along one.
const o={}, me=G.me, R=G.road, all=R.trails(0,60000), O=G.origin; o.count=all.length; o.first=all.slice(0,4).map(t=>[t.z0|0,t.z1|0,t.D|0,t.side,t.long?1:0]);
let worst=0, high=0; for(const t of all) for(let z=t.z0+2;z<t.z1-2;z+=2){ const a=R.trailY(t,z), b=R.trailY(t,z+2), dx=R.trailX(t,z+2)-R.trailX(t,z); worst=Math.max(worst,Math.abs(b-a)/Math.hypot(2,dx)); high=Math.max(high,Math.abs(G.height(R.trailX(t,z),z)-a)); } o.steepest=+worst.toFixed(3); o.heightOff=+high.toFixed(2);
const pl=G.places.plan(0,60000); o.onSide=pl.filter(p=>p.on).map(p=>p.on.c+' '+p.type+' '+(p.z-p.on.z0|0)).slice(0,60); o.main=pl.filter(p=>!p.on).length;
const t=all[0], p3=(z,h=0,s=0)=>V(R.trailX(t,z)+s-O.x,R.trailY(t,z)+h,z-O.z); await warp(t.z0-30,3000);
const m0=t.z0+20; cam={p:()=>V(R.trailX(t,t.z0-12)-O.x,R.trailY(t,t.z0)+2.2,t.z0-12-O.z),t:()=>p3(t.z0+t.R*.7,.5)}; await wait(500); await shot('junction'); cam={p:()=>V(G.roadX(t.z0-40)-O.x,G.height(G.roadX(t.z0),t.z0)+30,t.z0-60-O.z),t:()=>p3(t.z0+t.R,0)}; await wait(500); await shot('junction_air'); cam=null;
const put=async z=>{ const c=G.spawnCar('muckle',{pos:p3(z,.7).toArray(),yaw:Math.atan2(R.trailX(t,z+4)-R.trailX(t,z),4),wear:.1,fuel:30}); steps(60); P.sit(me,c,0); await wait(500); return c; };
await warp(t.z0+t.R,2500); const c=await put(t.z0+t.R); await shot('track_seat'); cam={p:()=>p3(t.z0+t.R-60,24,-20),t:()=>p3(t.z0+t.R+60)}; await wait(400); await shot('track_air'); cam=null;
const h=()=>{ const p=c.body.translation(), z=p.z+O.z; return [z-t.z0|0,+(p.y-R.trailY(t,z)).toFixed(2),+(p.x+O.x-R.trailX(t,z)).toFixed(2)]; }; o.rest=h(); 
const s=pl.find(p=>p.on===t&&p.kind==='building'||p.on===t&&p.type==='depot'); if(s){ await warp(s.z,3000); cam={p:()=>at(s,-24,14,-24),t:()=>at(s,4,1,0)}; await wait(500); await shot('building'); o.shown=s.type; }
return o;
