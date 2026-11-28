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
