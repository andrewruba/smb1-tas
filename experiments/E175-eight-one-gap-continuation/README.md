# E175 · Retain running speed at the first 8-1 gap after the earlier 4-2 warp

R000 reaches playable 8-1 on 7933, playable 8-2 on 10979 and the
displayed axe on 17868. E117's earlier World 8 pipe on 7712 ties 8-1
control but changes the phase of enemy contacts. Its past repair
reuses R000's inputs and never makes the original 8-2 split. The
[E117 result](../E117-four-two-interleaved-source-brake/README.md)
reports a death on 9105. Its original-start trace shows the first
fall at 8508, a new 8-1 life on 8669 and the later death on 9105.

## Starting state and hypothesis

Use E117's generated `repaired-drop.fm2` from power-on through 8101.
The pinned E117 traces place both that route and the verified tie at
X418.0625 and raw speed 40 on 8101. The earlier route has already
landed at Y176 while the verified tie is at Y167. On the next three
neutral updates the earlier route loses three raw speed units. It
stays behind after the next stomp sequence and reaches the later
ground at X729.875 on 8226. On 8227 the neutral row drops speed to
39, then Right without B drops it to 24 on 8228. It falls at the
next floor seam. The verified tie remains at raw 40 on 8228, crosses
the seam, and keeps the intended route.

In `X_Physics` and `OnGroundStateSub`, Right+B refreshes the running
timer when direction agrees with motion. Preserve performance with
that input at the earlier landing and across the later seam. A short
jump from the later landing may clear the seam at running speed if
the necessary position or ground phase differs on the earlier route.
The controller repairs need live emulator evidence through the seam
and through subsequent obstacles. An alternate 8-1 route is relevant
if a future 4-2 improvement reaches the same or a related enemy phase.

## Bounds and score

Compare five early preparations. Preserve the original rows or
hold Right+B starting on 8102–8105 through 8112. For each, compare
the original seam inputs, Right+B starting on one of 8226–8230
through 8247, or a running jump on 8227–8230 with A held for one,
three or six updates. The jump arms hold Right+B on 8227–8247.
Restore the original suffix after 8247. Preserve controller 2 and the
original command rows throughout.

This defines 71 distinct changed movies and one direct and restored
control. Run through 11020 with a ceiling of 221,188 emulated updates.
Observe a live seam crossing after 8233,
the first failure if any and the actual start of playable 8-2. Take
the best verified local movement or a candidate that reaches 8-2 to
pinned original-start FCEUX. A movie that reaches playable 8-2 by the
baseline split also earns a calibrated full-run replay and ending
check. Work from the actual comparable split for any timing claim.

```sh
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py \
  drop --export-full local/experiments/E117/repaired-drop.fm2
python3 experiments/E175-eight-one-gap-continuation/scout.py --check
python3 experiments/E175-eight-one-gap-continuation/scout.py
```

Generated configs and unselected runs stay under ignored
`local/experiments/E175/`.

## First gap cleared

The native screen completes 71 changed controller histories and the restored
comparison. Sixty-nine changed histories cross X752 without falling through
the floor, including 60 on 8235. None reaches playable 8-2. The selected
[running gap movie](candidates/running-gap.fm2) holds Right+B from 8102
through 8112 and from 8226 through 8247. Original-start FCEUX confirms
X752.9375/Y176 and raw speed 40 at 8235. It then deviates at another
floor seam and drops to speed 24 before the 8298 jump. It jumps from
X893.8125 at raw 29, compared with X908 at raw 40 on the preceding
update of the verified tie. The nearby Koopa contact on 8318 is lethal.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E175-eight-one-gap-continuation/candidates/running-gap.fm2 \
  --out local/experiments/E175/fceux-running-gap-001 --start 8101 --end 8330
```

## Preserve pace into the next Koopa jump

Use the gap movie through 8247 at X782.9375/Y176 and raw 40, only 1/16
pixel behind the verified tie. Preserve running speed through the next
two floor seams using one of three preparations: hold Right+B from
8248, hold it from 8257, or add B to the inherited Right rows while
preserving every horizontal direction. At frames 8294–8304 hold Right+B
and use one fresh A starting on 8295–8301 for one, two or four updates.
In a separate comparison, keep the original rows at and after the
8298 takeoff, allowing the speed improvement alone to change the
contact. Resume the unchanged movie by 8305. Keep both movie commands
and controller 2. This defines 66 changed histories at most, scored
through 11020 for the actual playable 8-2 split. Independently replay
the best changed contact and any candidate that reaches the split in
pinned FCEUX. Run full calibrated timing if it starts 8-2 by 10979.

```sh
python3 experiments/E175-eight-one-gap-continuation/tail.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E175-eight-one-gap-continuation/candidates/running-gap.fm2 \
  --config local/experiments/E175/tail.json --out local/experiments/E175/tail-001
```

## Verified continuation

All 66 changed histories and the restored comparison complete. Thirty-nine
reach the next running checkpoint beyond the Koopa at 8321. Four survive
through 11020. No history reaches playable 8-2 by that horizon.

The [one-update jump](candidates/next-koopa.fm2) holds Right+B from 8248
and jumps on 8295. Pinned FCEUX confirms X967.9375/Y149 at raw 40 on
8321 and a stationary stall near the next pipe at X1202.875 on 8430.
It remains in 8-1 at 11020, or 41 frames after R000's playable 8-2.
The two replay witnesses match all 66 overlapping full native RAM
samples. The repaired gaps are available for a later continuation if
required by a faster 4-2 split. Neither repair measures a section or
full-run saving. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E175-eight-one-gap-continuation/candidates/next-koopa.fm2 \
  --out local/experiments/E175/fceux-next-koopa-001 --start 8277 --end 11020
python3 experiments/E175-eight-one-gap-continuation/catalog.py \
  | diff -u experiments/E175-eight-one-gap-continuation/evidence.json -
```
