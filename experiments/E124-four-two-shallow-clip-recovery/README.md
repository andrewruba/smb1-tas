# E124 · Recover from the earlier shallow 4-2 clip

R000 remains the parent record at 17,868 displayed frames. E122
enters the correct 4-2 source pipe on 7161 and the World 8 pipe
on 7711. An earlier source entry or a different useful camera
state could move the last pipe onto the 7710 timing gate.

## Shallow start and departure inputs

Reduce the original 6773 clip jump to an eight-update A hold
through 6780. The two exact inputs in `recover.py` originate
in the E122 shallow-contact scout. Their first wall floor is
6790 at Y128, camera 357, timer 16 and collision mask 254. The
force-24 start has X470.375 and the force-80 start has
X470.3125. The established E122 clip lands farther east on
6796 and later preserves at least 132 integer camera pixels.

The shallow wall occupies the right side sample at X+13/Y+24.
`JumpSwimSub` masks Right at the beginning of the jump. A
grounded Left or Left+Right before A may avoid clearing the
horizontal speed too soon or hold the double-friction facing
through the exit. Repeat the same 384 trials from each of the
two exact starting movies. Jump directly on 6791 or use
Left+B or Left+Right+B on 6791 and jump on 6792. Independently
choose the first three airborne directions. The direct launch
uses all directions, and the prepared launch uses neutral or
Left on its first update. Hold A for one through three
updates. Keep B held and use Right continuously after the
three test updates through 6819. Include direct and restored
parent controls. Keep command rows and controller 2 intact.

Measure upper floor, raw speed and integer camera separation.
Use the E122 ordinary source gate X1336.625 on 7152. With
maximum ordinary motion of 2.5 pixels per update, this needs
at least X564.125 on 6843. A lead at the target also needs
132 or more integer camera pixels for the ordinary pipe
approach. The arithmetic excludes new collision displacement.

```sh
for seed in 24 80; do
  python3 experiments/E124-four-two-shallow-clip-recovery/recover.py "$seed" --check
  python3 experiments/E124-four-two-shallow-clip-recovery/recover.py "$seed"
done
```

Pin the best separation witness in FCEUX from power-on and
compare the available full RAM snapshots. Exhaustive native
output and unselected replays stay in `local/experiments/E124/`.

## Intermediate contact heights

Replay the common launch through 6772. Use the first fourteen
airborne steering updates from each of the two shallow seeds
and three E122 approaches. Hold A for eight to eleven updates.
From the end of the stored steering sequence continue Right+B
until a one- or two-update Left+B pulse starting on 6786–6791,
which can also replace the end of that sequence. Then hold B
through 6802. This places intermediate jump heights on the
same input family that contains both the shallow and deep
observations. It differs from E121's consecutive brake and
coast phases. It tests 240 changed input configurations and
both parent controls, at most 14,032 native advances. Inspect
the first Y128 floor, side mask and camera. Only an earlier or
farther inward viable foothold earns a departure sweep.

```sh
python3 experiments/E124-four-two-shallow-clip-recovery/contact.py
```

## Verified result

Both 384-configuration departure batches completed, each
with 383 distinct changed movies and a passing restoration
check. For the [selected exit](candidates/shallow-exit.fm2),
Left+Right+B on 6791 sets facing 3. A+B on 6792 preserves
that facing on takeoff, and Right+B follows. The last wall
contact on 6793 resets the side timer to 16. Mario reaches
X480.1875/Y112 with raw speed 23 and camera 357 on 6808.
On 6819 he reaches X500.375/camera377 at raw speed 34,
retaining 123 integer pixels of separation. The force-80
witness gives the same separation and finishes that update
1/16 pixel farther west. Pinned FCEUX matches the selected
force-24 exit from the original start.

The farthest tested 6819 position is X501.875 with only
120 integer pixels of separation. Even immediate full speed
could take that position only to X561.875 on 6843, 2.25
pixels short of the optimistic ordinary approach. These
exits did not earn a source-pipe continuation.

All 240 intermediate-height configurations completed. Each
of the shorter holds produced the earlier floor with the
right-side obstruction still present. The 11-update hold
reached the deeper E122 floor with the opposite collision
mask, matching the best existing contact.

| A hold | Changed floors | First floor | Farthest X at first floor | Camera |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 6 | 6790 | 470.375 | 357 |
| 9 | 5 | 6792 | 471.3125 | 357 |
| 10 | 3 | 6794 | 472.25 | 357 |
| 11 | 22 | 6796 | 479.5625 | 361 |

[`catalog.py`](catalog.py) checks the [compact evidence](evidence.json)
against the exact native input definitions and independent
passage replay.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E124-four-two-shallow-clip-recovery/candidates/shallow-exit.fm2 \
  --out local/experiments/E124/fceux-shallow-exit-001 --start 6772 --end 6819
python3 experiments/E124-four-two-shallow-clip-recovery/catalog.py
```
