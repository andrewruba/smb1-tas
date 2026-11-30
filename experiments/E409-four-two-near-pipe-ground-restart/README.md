# E409 · Accelerate under the first 4-2 pipe plant after the skid threshold

R000 is the parent. E311 takes the intended 47/0 source pipe on
7161, the World 8 pipe on 7711 and playable 8-1 on 7933. A useful
ordinary approach reaches X1336.625 at raw speed 40 with at least
132 integer camera pixels and destination 47/0 on 7152. Verify a
correct source latch by 7160 and keep 47/0 through descent. Then
check the World 8 pipe by 7710, playable 8-1 by 7912 and the
calibrated original-start displayed axe.

## Starting state and explicit input

Use the pinned E130 [near-pipe interior](../E130-four-two-shelf-descent/candidates/near-pipe-interior.fm2),
SHA-256 `fbd44c4926be0f3497dc798b1e8df58539d99300b80895aadaf2457832b5a8c1`.
Its original-start FCEUX trace `fceux-near-pipe-interior-001` has
SHA-256 `e1564f40530343388c34acff6b161d9a301c5c96954b1c320ecd412537bc8f23`.
On 7062 it has X1151.375/Y144, camera X1034, raw and cached
speed zero, force 36, left facing and movement, left blocked,
and side timer 16. E130's `pipe-depth-001` native trace has the
other 7062 Y144 interior supports, with different X fractions,
cached speeds and forces. Its SHA-256 is
`d28250c5070c9bce7b11d8816fca32d5fd4a4af099652683cae1fb35310a95a0`.

E130's `pipe-exit-running-001` trace, SHA-256
`75e3a6f03f6dccaefbece17715cfbd5761c96dbdf5766a71e36e47c22e72b66b`,
records the nearest fixed comparisons. The prior four-update
Left+Right+B pulse on 7074 starts with cached speed 9 and
triggers a skid reset. The unbroken `r7063-s0-d0-h0` run
instead reaches X1156.875/Y144 on 7075, raw and cached speed 11,
force 108, facing and moving right at camera X1034, timer 4.

The explicit comparison keeps Right+B on **7063–7075**,
uses **Left+Right+B on 7076–7087**, then **Right+B from 7088**.
At cached speed 11 the simultaneous directions can set facing
3 without the low-speed skid. The pipe masks Left in movement.
Subsequent walking steps can add 304/256 raw speed units while
facing differs from moving. The projected escape is X1171.9375
on 7088 at raw 25 after switching back to Right+B, one update
before the archived running escape. This is pretrial arithmetic.
It leaves only about 125 camera pixels and still trails the
7152 position target, so another supported speed or timer
phase would be needed for a useful continuation.

## Bounded exact comparison

1. Authenticate the pinned root, both native trace receipts and
   every selected native candidate. Take at most the 42 recorded
   E130 first Y144 supports on 7062 with the left-side mask.
   Deduplicate by complete modeled movement, actual terrain and
   active plant phase. Check original restoration, the archived
   neutral inward corrections, and the fixed 7074 skid and
   running controls. Read `X_Physics`, `GetPlayerAnimSpeed`,
   `ImposeFriction`, `ImpedePlayerMove`, `RunNormalEnemies`,
   `MovePiranhaPlant` and `PlayerEnemyCollision` in the byte-
   verified PRG0. Validate the pre-move Mario and plant boxes and
   the internal collision parity against the available E130
   records. The plant at X1160 reaches Y144 on 7088 in the
   running control, making 7089's odd movie update a relevant
   collision check at Y144. A player left edge beyond the plant
   needs integer X1171. Keep differing plant phases separate.
2. Reuse the ordinary dry step and E369's box checks adapted to
   the observed X1160 plant. Run the explicit delayed pulse as
   a diagnostic. From each archived Y144 phase, use independent
   supported grounded dry controls through the first east
   clearance or 7089. Include both horizontal directions and
   B choices. The first comparison stays on Y144 below the
   plant. Record a departure from that footing separately. Check
   live X1171 clearance, raw speed, force, last held update and
   actual camera. Compare each state with the favorable E378
   cap and hold bound to the 7152 pace and camera gate. Allow up
   to four million exact movement checks and 120,000 states per
   layer. Limit favorable arithmetic to 400,000 cache states and
   six million reset checks with its conservative fallback.
   Report any interrupted layer or unsupported terrain or actor.
3. Only clearances that still admit the joint gate earn a carry.
   Deduplicate by frame, complete movement, terrain and plant
   phase. Compare up to six distinct starts ranked by joint
   projection. Allow fresh A and independent ordinary dry
   movement past the X1216 ledge and tall pipe through 7152.
   Allow at most one million exact updates per start, six
   million total and 120,000 states per layer. Check the measured
   plant in its verified window and keep any unclassified later
   actor contact for actual replay. A modeled pace or camera
   improvement needs the other gate before further playback.
4. An exact joint pass earns up to four native controller
   replays through 7152 and one original-start pinned FCEUX
   confirmation. Continue a confirmed pass through the actual
   source, World 8 and finish gates above. Use no changed
   controller gameplay without a modeled pass. Preserve both
   controller ports and original movie commands outside the
   defined controller 1 edits. Keep raw traces under
   `local/experiments/E409/`.

## Result

The 42 native Y144 rows reduce to 31 distinct full movement
states. They share the same loaded terrain and plant phase.
The pinned neutral and running controls and the native early
skid match 56 movement and box updates. The skid loses Mario
on 7089 at X1162.1875/Y144, still inside the plant's horizontal
box.

The delayed pulse keeps increasing raw speed. On 7076 the
first Left+Right+B update reaches raw 12 with force 4, facing
3 and moving right. On 7087 it reaches raw 24 at X1170.375.
Switching back to Right+B gives these first east clearances.

| Comparison | First clearance | X | Raw speed | Camera | Integer separation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pinned E130 uninterrupted Right+B | 7089 | 1172.3125 | 23 | 1047 | 125 |
| Delayed pulse in the model | 7088 | 1171.9375 | 25 | 1046 | 125 |

The modeled one-update clearance gain holds no extra camera
separation. Its favorable forward-only bound reaches
X1328.875 on 7152, **7.75 pixels short** of the pace target.

The independent grounded comparison finishes **1,450,400**
exact movement checks. The largest layer has 10,124 states.
All 31 origins lose the joint position and camera projection
by 7075. The run records 951,628 joint rejections, no
unsupported terrain, actor exclusions or incomplete layers.
The favorable arithmetic uses 48,098 cache states and
1,459,286 reset checks with no limit or fallback. None of the
checked below-plant starts earns a carry or a changed gameplay
replay. The source and playable timing remain unchanged.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E409-four-two-near-pipe-ground-restart/restart_pipe.py search \
  | diff -u experiments/E409-four-two-near-pipe-ground-restart/evidence.json -
```
