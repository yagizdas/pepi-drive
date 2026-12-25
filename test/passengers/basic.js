const e = newCar(); P.sit(G.me, e, 0); run(.5); out.seat = G.me.seat; out.mounted = [...G.ents.values()].filter(x => x.mount).map(x => x.kind + '@' + x.mount.slot + ' ' + x.mount.pos.map(J)); 
launch(e, 50); out.kmh = J(kmh(e)); out.z = J(e.p.z); G.me.yaw = 0; G.me.pitch = .1; run(.3); await shot('driver');
P.stand(G.me); P.sit(G.me, e, 1); G.me.yaw = .35; G.me.pitch = .35; run(.3); await shot('passenger');
G.me.yaw = 0; G.me.pitch = 0; press('KeyQ'); run(1.2); out.lean = J(G.me.lean); await shot('lean'); G.me.yaw = -.9; run(.2); await shot('lean2'); press('KeyQ', false); run(.5); out.log = log; out.sounds = sounds; return out;
