// The last machine: at its foot, in its seat, the strap, the cuffs, the waking, the glasses, black. Seconds count from sitting down. G.beyond.hold keeps the page from starting a new trip.
G.beyond.hold = true; await go(3740); await go(3962); me.pitch = -.35; const m = [...G.ents.values()].find(e => e.kind === 'lastmachine'); await wait(600); await shot('e_foot');
P.sit(me, m, 0); me.pitch = .1; await wait(60); const w = G.beyond.book.wake, H = 5.5, T = async (u, n, f) => { while (G.time - w + H < u) await wait(20); f?.(); await shot(n); };
await T(.3, 'e_00'); await T(2.2, 'e_02'); await T(3.0, 'e_03'); await T(3.35, 'e_033'); await T(4.2, 'e_04'); P.input.fake('KeyF', true); await wait(80); await shot('e_pull'); P.input.fake('KeyF', false); await T(8, 'e_08'); const seat = !!me.seat;
await T(18, 'e_18'); await T(30, 'e_30'); await T(41, 'e_41'); await T(44.5, 'e_445'); await T(45.8, 'e_458'); await T(46.8, 'e_468'); await T(47.6, 'e_476'); await T(49.5, 'e_495'); await T(51.6, 'e_516'); await T(54, 'e_54');
return { seat, still: !!me.seat, owner: P.input.owner, cls: document.body.className };
