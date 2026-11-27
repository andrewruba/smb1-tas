# E116 — Carry the faster 1-1 surface approach into the earlier flag floor

R000 starts playable 1-2 on 2486. The same ending path can start it on
2465 if the six-interval timer is written by 1816. E047 writes it on
1817. An ordinary Y164 grab on 1287 with stored moving direction 2
and at least 3/16 pixel of X fraction would reach the castle on 1413
in the verified walking model. An actual timed transition is required.

E080's `stair1-j1230-h2` phase movie reaches grounded Y176 on 1284,
one update earlier than R000, at X3157.3125, raw speed 0, X force 56,
cache 2, facing and moving 2, and collision mask 254. A nearby pose
with the same movement state would need X3158.3125 before the fresh
jump. The Left+A, neutral, Right sequence loses two sixteenths before
the Y164 side check. E090's verified surface edits gain up to 5/8
pixel, but its search retains two A updates beginning on 1213.
E080's earlier landing uses only one A update there. Test the
composition and nearby stair holds directly.

The horizontal lead cannot simply be added to the later floor X.
On 1281 the E080 parent is X3155.9375/Y166. The first flag-base foot
overlap starts at X3156, so extra position can take the collision one
update earlier. The inward foot correction can clear Left on the
following update, which affects the next side sample when Mario
lands. Observe both corrections and the actual landing, fresh A
edge, and contact. Source anchors are `CheckForJumping`,
`DoFootCheck`, `DoPlayerSideCheck`, `ImpedePlayerMove`, and
`FlagpoleRoutine` in pinned PRG0.

## Fixed inputs

Use E047's original-start `phase-six-grab-right.fm2` through 1048.
Keep the E080 one-update A on 1213, and replace the later jump with
an A press on 1229–1232 held one to three updates. Pair each with
one of four previously measured surface schedules: inherited,
Right moved from 1070 to 1066, that change plus Right on 1078, or
all three changes plus Right on 1082 and 1083.

For each pair, use the inherited cap inputs or add Right on 1280,
1281, or both. A fifth variant uses Left alone on 1281. Keep
Left+Right on 1283. On 1284 try neutral, Left or Right. Press fresh
A on 1285 with Left or neutral, then neutral on 1286 and Right on
1287. Preserve all other rows and the original controller 2 and
movie commands. The four batches each contain 360 changed histories,
one parent episode and one restored check. Each runs through 1295
with a ceiling of 90,462 native updates.

Keep the actual early floor, flag frame, Y, X fraction, moving
direction and clock. An earlier low grab or a rising Y165–167
grab earns a separate 1-2 timing replay. Replay the closest early
floor or a qualifying contact in pinned FCEUX from power-on.

```sh
for start in stock quarter combined combined-force; do
  python3 experiments/E116-one-one-early-floor-composition/scout.py "$start" --check
  python3 experiments/E116-one-one-early-floor-composition/scout.py "$start"
done
```

Unselected exports and full traces stay under `local/experiments/E116/`.

## Results

All 1,440 changed histories and four restored parent checks completed.
There were 840 early floor contacts and 510 initial flag grabs. All of
the changed grabs occurred at Y157 or Y160 and entered engine 4 for
flag lowering. None supplied the early low grab or a Y165–167 contact
to time through the earlier 1-2 boundary.

The best early floor improved on E080 by 1/16 pixel, reaching
X3157.375/Y176 on 1284. A fresh Left+A on 1285 produced the intended
rise to Y164 on 1287, at X3157.25, still 0.75 pixel short of the shaft.
The faster approach retained its 5/8-pixel lead on 1280, before the
right foot overlapped the base on 1281. That contact zeroed horizontal
speed one update earlier. A side correction took another pixel on 1282,
and the selected route landed at X3154.25 on 1284.

| Pinned FCEUX witness | 1280 X | First base correction | 1284 floor X | Rising 1287 X/Y |
| --- | ---: | ---: | ---: | ---: |
| [Early floor](candidates/early-floor.fm2) | 3153.4375 | 1282 | 3157.375 | 3157.25 / 164 |
| [Faster approach](candidates/faster-approach.fm2) | 3154.0625 | 1281 | 3154.25 | 3153.5625 / 164 |

Both selected movies replay from power-on in pinned FCEUX 2.8.0.
All 2 KiB of internal RAM match the native traces on all 17 observed
updates per movie. See the [compact evidence](evidence.json) and
[catalog script](catalog.py). The tested compositions produced no
qualifying timing replay.

```sh
for label in early-floor faster-approach; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E116-one-one-early-floor-composition/candidates/$label.fm2" \
    --out "local/experiments/E116/fceux-$label-001" --start 1279 --end 1295
done
python3 experiments/E116-one-one-early-floor-composition/catalog.py
```
