# E296 · Check earlier pipe support and Paratroopa contact in 8-4

R000 enters the raised pipe on 16184 and begins playable fish-room
control on 16354. The earlier pipe needs both feet aligned and
effective Down on 16183. The published Fire Mario donors in E240
arrive in room two with the same horizontal state as R000. E287 found
a useful ceiling bounce if a Y96 wall foothold is available one
update earlier. Check whether an earlier decorative-pipe support or
the nearest later Paratroopa can provide that missing opportunity.

## Decorative pipe

The first right-foot overlap of the decorative pipe at X2272/Y160
requires integer X2260. E129's room-two position allowance gives at
most X2259.8125 on 16098, **3/16 pixel short**. The E089 pinned
movie lands at X2261.0625/Y128 on 16099. The right side probe can
reach the pipe at X2259 if Mario has fallen to Y136, but that
collision does not supply the foot check's grounded state.

The last possible Y128 takeoff is X2300.9375, as E089 verified.
The raised pipe's first foot overlap is 48 updates away at the
running cap. Even with A held for the full ascent, the jumping
player reaches integer Y45 at the apex, so Fire Mario's standing
head stops short of the ceiling. Its Y+4 probe reaches Y49 while
the actual ceiling ends at Y47. E287's standing-head rebound
therefore requires a higher launch than the decorative pipe provides.

## Later Paratroopa

E025's original-start replay loads the X2480 Paratroopa on 16112
with camera X2181. The ordinary loader needs camera X2177. E181
granted a three-pixel camera move at 80 pixels of player separation.
`ScrollHandler` reduces that move to at most two pixels in the
80–111 band. The preceding player X must be at least 2255 for that
band, or 2286 for a full three-pixel move at separation 112 or more.
Even E129's generous bound gives X2254.8125 on 16096, so the actor
cannot load before 16098 under these conditions.

Grant the actor half a pixel of westward motion on both the birth
and contact updates. The actor's left box edge is X2447 on 16167,
one pixel east of Fire Mario's relaxed right edge X2446. The first
horizontal overlap is on 16168, but E129 and both E240 archives give
an odd game counter on that equivalent update. The collision check
runs on even counts, so the first eligible stomp is 16169. This
grants the earliest loader, no slot delay and an uninterrupted
running line, and does not require a real vertical overlap yet.

With an ordinary actor apex of Y141 and shared player box bottom
Y+32, the highest granted player stomp starts at Y118. Fourteen
updates remain. Grant any gravity from 30 to 144 per update in
1/256-pixel units and choose the latest acceleration that yields
nonnegative vertical speed. The best descending position is then
Y77.78125, still below the Y64–68 landing band. The actor would need
Y132 or higher at the same time, or a sufficiently earlier stomp.
Its ordinary floor jump cannot land on the Y144 hidden-block or
raised-pipe row to start a higher jump. At its best Y141, its
underfoot probe at Y+24 reaches only Y165.

The bounds cover ordinary running, camera movement and these stock
terrain and actor sources. They use existing traces and code
arithmetic, with zero new gameplay trials and no measured gain.
[Compact evidence](evidence.json)

```sh
python3 -B experiments/E296-eight-four-raised-pipe-approach-bounds/audit.py \
  | diff -u experiments/E296-eight-four-raised-pipe-approach-bounds/evidence.json -
```
