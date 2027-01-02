# The meeting server got stricter (2026-12-30)
Since that day nobody could join: 0.peerjs.com hangs up (1008) on fields PeerJS itself does not send, and on messages to oneself. Pages from before (up to PROTO 28) cannot meet any more.

- PROTO 29. The locked part of the offer sits in `metadata`, the place PeerJS has for what an app wants to add. Answer and candidates go in the usual form, open.
- So the answer is not locked any more. Instead the host's first word on the direct line names its certificate, locked with the code (`cert` in `rtc`); the guest says nothing before that fits. On the relay the guest asks for the host's half of the key, locked too (`hello`). Check: `node test/net/impostor.mjs`.
- No more writing to oneself to see whether the meeting socket lives. The host dials again instead (`renew`): friend lost, network back, computer slept, three quiet minutes. The 1008 of the replaced socket is normal.
- Relay: Chrome's first connection to broker.hivemq.com hung for good in every try that evening, the next one worked. `dial` starts further ones while nothing answers and takes the first.
- An invite link on Windows first tries the program (toapp.js); tests with two browsers there should type the code.

# Connections (2026-12-27)
The user: "p2p multiplayer kept breaking". All in `src/mods/net.js`. Not known which of these it was that evening; all were reproduced with `node test/net/cut.mjs <how>`.

- **The host's meeting socket could be dead without anybody knowing** (network changed, laptop slept): the room kept showing its code, nobody could come back. Now the host writes to itself through the public broker every 12 s and whenever a friend is lost (`probe`, `echo`); no answer in 5 s = dial again with the same token.
- **The relay (MQTT, for whoever cannot be reached directly) hung up at the first lost packet.** Now both sides keep what they sent (`sent`), hold what came too early (`early`) and ask again (kind 5). A line that is cut or silent for 4.5 s is dialled again and goes on where it was. broker.hivemq.com takes 2 to 3 s for about one connection in five, so a new line gets 9 s. test.mosquitto.org (3 to 10 s) and broker.emqx.io (lost three quarters of the packets) are no use as a second relay.
- **Coming back**: 90 s of trying instead of 28 (28 still if the host's page was closed: message `drop`), an unanswered call is repeated after 6 s, somebody who was on the relay does not wait for the direct line again (`hurry`). They get the seat back they had (`sat`), the wheel too.
- **Diary**: `G.net.diary`, developer mode "Copy connection notes": when each line came, went and why. No codes, no addresses. Ask for it first when somebody reports trouble.
- `PROTO` stays 8: an old page still meets a new one if both know the same things, only without asking again on the relay.

## Small things (2026-12-27)
- PROTO 9. Developer mode works for guests: `ask` in dev.js sends the command through the satchel (`G.bagActs.dev`), the host runs it, `devsaid` brings the answer back. Travelling takes everybody along.
- `src/input.js`, `steady`: single wild mouse jumps (a known fault of Chrome on Windows) are dropped; on Windows raw mouse movement is asked for.
- `src/mods/far.js`: kilometres on the main screen, kept in localStorage.
- PROTO 11 (2026-12-28): the houses were redrawn, so an old page would see other walls and furniture than a new one. Raise it whenever houses move their furniture.
- PROTO 12 (2026-12-28): the same for depots, casino, car parts, hospital, caravan, bus shelter and toll booth.
- PROTO 32 (2026-12-31): road 4, the calm road. An old page does not know it and would lay other stops.
- PROTO 34 (2026-12-31): road 5, the calm road with thirteen lands (lands.md) and two more yards. Road 4 keeps nine.
- PROTO 35 (2026-12-31): battery, radiator and water cap of one car sit elsewhere (cars.md).
- PROTO 36 (2027-01-01): road 6 with plants up to the road (lands.md), rails at crossings, battery and radiator of pip and shiv in the back, strength of the weather.
- PROTO 40 (2027-01-01): a bigger casino with blackjack, things that hang in garage, motel and filling station are real (stops.md).
- PROTO 41 (2027-01-02): twenty more houses modelled anew (stops.md); solids were added at the end and some furniture stands elsewhere.
- PROTO 42 (2027-01-02): the same for the radio station and the drive-in.
- PROTO 43 (2027-01-02): park of doors, army post, lone garage and crushing ring modelled anew; a roadblock where the battlefield was.
- PROTO 44 (2027-01-02): buildings come from files (src/art/places/), so their dice fall differently and there can be a second one of a kind.
- PROTO 47 (2027-01-02): road 7, new things in the lands that stop a car or break, new roadside places, other pieces when something breaks (lands.md, stops.md, stuff.md).
- PROTO 15 (2026-12-27): the ending has another shape (the damper in the cold exhaust, a chamber behind it, motorbikes one rides instead of the bomb one carries).
- PROTO 19 (2026-12-28): two endings side by side, the host's choice for everybody ("Two endings" in colossus.md).
- PROTO 22 (2026-12-28): one ending again; two fans, the reactor round the corner, the Foreman instead of the motorbikes in there (colossus.md).

## Random play (2026-12-29)
- `test/net/chaos.mjs`: a host and two guests press their own keys at random near two cars and a heap of things; after every round each guest's world is compared with the host's, and a guest that hears nothing for more than a second is written down. Run it alone: several at once overload the computer, the host stands still, and everything looks broken. `WHY=1` prints what was sent, received and shown for whatever differs.
- The position (`e.p`) of something fixed onto a car is old by design. Compare the mesh.
- `test/net/wheels.mjs`: a guest works out the height of every wheel itself (`guestView` in vehicles.js), with the sums of `carStep`. Change both.
- Handlers of `mount` run on guests too. Only the host may change `state` there: a guest used to throw away the flat tyres it had just been told about.

## Controller, beta (2026-12-29)
- `src/mods/pad.js`. Off by default (Settings); while off no controller is looked for. Buttons press the same keys as the keyboard (`input.fake`). Stick and triggers only count where no key is held: `input.stick` behind `input.axis`, `G.pad.car` in `G.driver`.
- PROTO 27: a guest at the wheel with a controller sends `{ t: 'pad', s, g, b }` when it changes, and an empty one when it lets go. The host cuts it to size and keeps it on the player (`p.pad`). A guest with a keyboard sends exactly what it sent before.
- Only controllers the browser reports as `standard`. A steering wheel is not: the player shows it to the game once (`src/wheel.js`, page `wheel` in menu.js; kept in localStorage, pedals with a plug of their own work). No clutch, no H-shifter, no force feedback. Never tried with a real wheel, only `node test/wheel.mjs` (`KIND=one` for both pedals on one axis). The menu pages and lean-in minigames are not made for it yet.
- Other guests see the car turn, but not the hands of a guest who steers with a stick (they only know keys).
- Tests: `KIT=../vehicles/_kit.js sh test/places/run.sh test/pad.js out`, `node test/net/pad.mjs`, and `test/samekeys.js` (one drive with the keyboard; run it on the old and the new version. A few runs each: the car ends up to a metre and a half apart by itself).

## Voice chat (2026-12-30)
- `src/mods/voice.js`. Off by default: Off / hold Y / always, in Settings and on the friends page. The microphone is only open while online (or on those two pages, for the level bar) and is let go otherwise.
- 20 ms pieces of Opus (WebCodecs) on a second data channel, `voice`, unordered and without repeats (`link.fast`). The host passes a voice on only to who is within `RANGE` (45 m) + 3. No PROTO change: an old page closes the channel and simply hears nothing.
- Not over the relay: its line repeats everything lost, voices would pile up behind the game's messages. The settings then say "Needs a direct connection".
- Where it comes from: the head in this very picture (`mouth`), not `p.eye`. Cars: `G.sfx.shutOf` for both cars, nothing between people in one car. Houses: `walls`, 0 clear, .35 round the corner, 1 shut. It feels with a ball, not a line: a line slips through the gap between a closed door and its frame.
- The program (app/) refused every microphone up to 1.0.5. `app/main.js` now allows sound, never a camera; app 1.0.6 is the first version with it, older programs renew themselves once it is released.
- Which microphone (2026-12-31): a list under Voice chat, kept in localStorage (`pepi-drive.mic`, id and name). Chrome takes `ideal` for the device as a hint only, so the chosen one is asked for with `exact`, and only if it is plugged in; otherwise the computer's own is used until it is back. Check: `node test/mics.mjs`.
- Tests: `PART=sound|place|key|car|pass|house node test/net/voice.mjs`, `node test/net/voicelive.mjs` (two browsers, real connection). They use the Mac's `say` as the microphone. Chrome's audio sandbox must be off for that, or the file stays silent.
- PROTO 45 (2027-01-02): `state.cut` of a zombie, which limbs are off (look.md).
