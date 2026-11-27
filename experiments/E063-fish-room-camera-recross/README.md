# E063 — Re-cross a camera pixel to load the 8-4 water warp

Parent R000 finishes at 17,868 displayed frames. In the flying-fish room it
loads water destination 2/0 at 16,515, at X3457/camera3345, then returns to
enter the pipe on 16,549 and gains water control at 16,719. E039's bounded
search did not improve those arrival times. Its earlier loaded leftward
witness had already crossed X3457.

## Mechanism and objective

Maru's publicly shared no-L+R movie gives a different way to load this
destination. An independent movement model reports a skid from X3456.0625 to
3455.9375 while the camera stays at 3344. A rightward jump re-crosses the pixel
at X3456.0625 and moves the camera to 3345. The example is attributed to Maru
and the report reproducing the motion is attributed to mrwatts88. It supplies
a route to test under the project's ordinary NTSC warps rules, which allow L+R.
[Author's movie discussion](https://www.speedrun.com/smb1/forums/1wd01)
[Independent motion report](https://github.com/mrwatts88/smb1-tas/blob/main/docs/experiments/N12-w84r3-clocked-bound.md#marus-inputs-no-leftright-the-audit-fails-and-why-f340)

`MoveObjectHorizontally` returns the signed integer displacement after its
fraction carry (prg.asm6487–6537). `ScrollHandler` at4165 adds a one-pixel
positive step when the prior rendered relative X is at least 80 and scrolling
is unlocked. Negative movement leaves the camera in place. `ParseRow0e` at6996
sets the destination from the stream when it becomes eligible. The source
explains how a re-cross can move the camera. The actual destination and route
payoff are measured in the unmodified game.

Observe the prior visit to pixel 3456, retreat to 3455, then a positive
one-pixel scroll on the re-cross, with first actual destination2/0 and no
intervening visit to pixel3457. Prior loading and comparable pipe contact
are scored separately. A correct earlier water-ready state is the gate for
a continuation. Success requires a complete original-start pinned FCEUX
replay with the calibrated displayed endpoint below17,868.

## Frozen native pilot

The verbatim public donor is ignored local input
`local/reference/maru-rtarules-6456-related.fm2`. The adapter enables the second
port with a neutral mask on every row, as required by the shared harness. It
preserves all17,882 controller-1 rows and command bytes in the same order.
It does not count as a new controller-1 history.
[Public donor input](https://github.com/mrwatts88/smb1-tas/blob/main/data/wr/maru-rtarules.fm2)

- Observe the adapted Maru movie after consuming row16,463. The configured
  no-op and automatic baseline evaluate the same original P1 history; the
  independent restoration control repeats it. The public movement-model trace
  is a hypothesis input and can disagree with the live game's phase.
- Transfer Maru P1 rows16,465–16,560 onto the full R000 movie with offsets
  2–6 frames earlier after consuming R000 row16,457. The donor's four-row
  brake/coast sequence and its two-row rightward jump preparation each move
  independently by −2 to +2 updates within their respective input segments.
  The first preparation mask is either R+B or L+R+B. Exactly250 changed
  histories, with one automatic baseline and one unchanged restoration run.
- Both batches end at16,755. Full after-frame RAM is retained over16,490–16,534
  plus event context. Watches include the reported scroll step, relative X,
  parser task and destination. Each candidate inherits R000 outside its
  defined edit window and keeps the original reset commands and controller2.
  The fixed post-transfer suffix can miss later navigation, so arrivals are
  first tested at the correct water-ready state, before water inputs matter.

The two jobs allocate at most108,892 native updates, including power-on
prefixes and restore controls. No adaptive search, RAM writes, emulator
modification or later repair is included. `definition.json` pins execution
inputs. If the donor native run disagrees with the model, retain the actual
observations. A later FCEUX replay or suffix repair requires a bounded
follow-up definition.

```sh
python3 experiments/E063-fish-room-camera-recross/generate.py
python3 experiments/E063-fish-room-camera-recross/generate.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E063/generated/donor.json \
  --movie local/reference/maru-rtarules-e063-neutral-p2.fm2 --out local/experiments/E063/donor-001
python3 scripts/try_inputs_v3.py --config local/experiments/E063/generated/pilot.json \
  --out local/experiments/E063/pilot-001
```

The initial catalog and definition precede emulator playback. Preserve selected
input witnesses and compact evidence while keeping raw output local.

## Initial observations

The verified V3 executions completed 253 logical episodes, two unchanged
restoration controls and 108,892 frames. The neutral-second-port donor run
remained in title/demo mode at its terminal observation and had no qualifying
milestone. This observation did not reproduce the public model's route. The
raw donor still needs pinned FCEUX playback to distinguish a startup/core
mismatch from a difference in that observer's input handling.

Three R000 transfers loaded destination 2/0 by retreating from X3456 into
pixel3455 and then re-crossing to X3456, without reaching X3457 first in the
observed turnaround. The [fastest complete local transfer](candidates/o4-setup1-turn1-lr.fm2)
first visits X3456.25 on16,510. The camera is3344, and Mario is still grounded
at Y128. On16,512 X is3455.9375. On16,514 X is3456.0, the camera advances to3345,
and destination2/0 is written. This is one frame earlier than R000's load.
Correct pipe entry is16,553 and water readiness is16,723, both four frames
later than R000. The other two re-crosses did not show correct water readiness
by16,755 with their inherited return inputs. A fast camera load alone does
not meet the timing target.

## Grounded re-cross and original-start follow-up

At16,513 the selected transfer is X3455.9375, grounded at Y128, with speed0
and facing3 after L+R+B. Its first airborne rightward pixel move needs only
1/16px. Grounded Right+B or Left+Right+B at16,514 can potentially cross the
same integer position without the rising jump. This would remove that jump's
airtime and permits an immediate leftward run followed by a single pipe jump.
The prediction uses `GetPlayerAnimSpeed`, `ImposeFriction` and the
grounded-versus-airborne path at prg.asm4735–4802 and5055–5135.

The native parent is the selected pilot witness through16,512. Enumerate
R+B and L+R+B independently on16,513 and16,514. Use Left+B after the re-cross
with one Right preparation immediately before the return jump. Try jumps
at16,527/29/31/33/35 with A held6/10/14 frames, and independent
Down-only holds from16,546/48/50/52/54 through16,568. The twelve pairings
where A would overlap Down are discarded. The resulting288 new histories
end at16,755 with one unchanged baseline and restoration control, at most
86,982 total updates. Native observations qualify only for the unchanged
earlier-water and later calibrated-finish gates above.

Two additional unchanged original-start FCEUX observations are defined. The
raw Maru movie runs through16,800 to test whether its fish-room route actually
plays on this core. The selected R000 transfer runs through19,000 to verify
its re-cross, water control and any surviving finish. Neither run introduces
controller edits. The FCEUX timing monitor records camera and player positions
and room/timing fields. No further inputs are included in this definition.

```sh
python3 experiments/E063-fish-room-camera-recross/grounded.py
python3 experiments/E063-fish-room-camera-recross/grounded.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E063/generated/grounded.json \
  --movie experiments/E063-fish-room-camera-recross/candidates/o4-setup1-turn1-lr.fm2 \
  --out local/experiments/E063/grounded-001
python3 scripts/measure_timing.py --movie local/reference/maru-rtarules-6456-related.fm2 \
  --limit 16800 --out local/experiments/E063/fceux-donor-001
python3 scripts/measure_timing.py \
  --movie experiments/E063-fish-room-camera-recross/candidates/o4-setup1-turn1-lr.fm2 \
  --out local/experiments/E063/fceux-air-001
```

## Grounded result and earlier running-state follow-up

All288 native grounded transfers achieved the new no-jump re-cross at16,514.
There were72 correct water arrivals. The earliest changed grounded history
entered at16,560 and reached water control at16,730, eleven frames later than
R000. Grounded acceleration after the re-cross was too slow in this family.
The airborne parent still reaches water16,723. Original-start pinned FCEUX
independently reproduced its X/camera retreat and load at16,514, its pipe
entry at16,553, and water control16,723. It reached no axe by19,000 with its
inherited suffix. The raw Maru FCEUX attempt stopped in the timing script's
FM2 reader before any emulation because the file has no second port mask.

The earliest observed airborne transfer still clears running-state flag40
on the extra leftward retreat frame16,512. The next experiment moves the
retreat one frame earlier by changing the fraction before the last brake.
In the capped air coast, adding Right to the existing B at16,481 predicts
the same position step that frame but changes force by456 modulo256.
Applying the later measured friction sequence gives X3456.0625 instead of
3456.25 on16,510. The skid on16,511 should then pass back to3455.9375 already,
without resetting the running-state flag. `X_Physics` can use that flag
for doubled air friction416 instead of304. This is a source calculation
until observed. The new route still needs the actual one-pixel re-cross,
correct water pipe, and earlier water control to qualify.

The early-carry family consumes the airborne pilot parent through16,480.
It applies R+B at16,481, follows the parent through16,511, then tries either
R+B or L+R+B at16,512 and R+B+A from16,513 for one or two updates. The return
runs Left+B, with one Right preparation just before the second jump.
The second jump starts16,531–16,537 with A held4/6/8/10/12 frames. The
Down-only hold starts16,545–16,549 and lasts through16,559. Schedules where
the second A hold overlaps Down are skipped. For the one-frame first A and second jump16,535–16,537, also test B-only
coasting on16,530–16,531. The predicted X and cap are unchanged across
those frames while the force changes. Exactly774 new histories and one
automatic baseline run through16,755, with an independent restoration
control and at most229,880 updates. The branch and re-cross have full RAM
observations. This family provides no authorization for adaptive breadth
or downstream repair.

Two unchanged FCEUX section replays through16,800 independently check the
grounded witness and the neutral-second-port Maru movie. The latter is the
same filename and SHA256 as the first native donor observation, which preserves
every Maru P1 input and command. Output lives in fresh local-only directories.

```sh
python3 experiments/E063-fish-room-camera-recross/early_carry.py
python3 experiments/E063-fish-room-camera-recross/early_carry.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E063/generated/early-carry.json \
  --movie experiments/E063-fish-room-camera-recross/candidates/o4-setup1-turn1-lr.fm2 \
  --out local/experiments/E063/early-carry-001
python3 scripts/measure_timing.py --movie local/reference/maru-rtarules-e063-neutral-p2.fm2 \
  --limit 16800 --out local/experiments/E063/fceux-donor-002
python3 scripts/measure_timing.py \
  --movie experiments/E063-fish-room-camera-recross/candidates/grounded-recross.fm2 \
  --limit 16800 --out local/experiments/E063/fceux-grounded-001
```

## Running-state result and earlier skid setup

All774 native changes preserved running-state flag40 at the re-cross, which
loaded the correct destination at16,513, two frames before R000. Sixteen
changed histories reached correct water. The fastest reached16,728, nine late.
Pinned FCEUX verified the grounded witness at16,514/Y128 with water at16,730.
It also reproduced Maru's published route in the neutral-second-port adapter:
X3456.0625 → 3455.9375 on16,517 with camera3344, then back to X3456.0625 on
16,519 with camera3345 and destination2/0. Maru reaches water at16,727.

A different earlier brake schedule has a source-predicted skid at16,510
and re-cross at16,512 while retaining running flag40. Use the later pilot
witness as the parent through16,469. Replace its four-frame brake/coast at
16,489–16,492 with B-only, and add Right to all20 capped coast updates
16,470–16,489, preserving A. The existing Left brake resumes at16,493.
Based on the original trace's capped speed40 and doubled friction456,
those20 Right inputs turn force96 to0. With the removed brake sequence this
predicts X3456.000/speed10 on16,509, X3455.875 after the next skid, and an
exact rightward re-cross to3456.000 on16,512. All of these are predictions
through an already loaded passage. The engine still has to deliver the new
position and destination.

Set L+R+B at16,511, R+B+A at16,512, then Left+B. Independently test no coast
or two B-only updates starting16,528–16,530, second jump16,533–16,537 with
A held5/7/9/11/13, with or without a one-frame Right preparation, and held
Down-only starting16,546–16,550 through16,560. Overlapping choices are
removed. Exactly896 changed histories and one automatic baseline run through
16,755, with one restoration control and at most273,297 total updates.
The project scores actual water control. Ordinary pipe side and height
checks are expected to remain limiting even when the second hop is earlier.

```sh
python3 experiments/E063-fish-room-camera-recross/skid_prefix.py
python3 experiments/E063-fish-room-camera-recross/skid_prefix.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E063/generated/skid-prefix.json \
  --movie experiments/E063-fish-room-camera-recross/candidates/o4-setup0-turn3-r.fm2 \
  --out local/experiments/E063/skid-prefix-001
```

## Earlier skid result and independent replay

All896 native changes loaded the water destination on16,512, **three frames
earlier than R000**. The measured path reaches X3456.0/velocity10 on16,509,
skids to X3455.875 on16,510, then crosses to X3456.0 on16,512 at velocity2
with the camera moving3344→3345. Running flag40 stays set throughout.
The fastest of10 correct water arrivals is16,725, six frames late. Its
second jump leaves the ground with walking speed and approaches the pipe at
raw−24. At16,548 it remains X3414.5, outside the pipe center. The loaded
destination lead did not survive the return.

The [selected earlier-skid movie](candidates/early-skid-recross.fm2) receives
one unchanged independent FCEUX replay through16,800, pinned by
`definition-skid-fceux.json`. This section replay verifies the measured
turnaround and water checkpoint. It is outside a full-run record comparison
because its independently scored water arrival is later.

```sh
python3 scripts/measure_timing.py \
  --movie experiments/E063-fish-room-camera-recross/candidates/early-skid-recross.fm2 \
  --limit 16800 --out local/experiments/E063/fceux-skid-001
```

Pinned FCEUX independently matched the earlier skid's crossing, first
destination at16,512, pipe entry16,555 and water readiness16,725. The four
native R000 families evaluated 2,208 changed controller histories. The
fastest measured water transition among their re-crosses is16,723, four
frames later than R000. These bounds close the tested grounded-start
setup and return schedules. A useful earlier crossing now needs a different
return height, an earlier airborne re-cross, or another way through the pipe.
No candidate beat the water checkpoint or the calibrated full-run benchmark.
