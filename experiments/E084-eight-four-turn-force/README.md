# E084 — Vary acceleration remainder on the capped 8-4 fish-room approach

Parent R000 is 17,868 displayed frames. E083 changed departure from the entrance and reproduced the stock turnaround. E039's finite beam and E063's camera re-cross retained faster destination loads, but their shorter outbound times did not yield an earlier return. This test retains the capped stock outward approach and varies its horizontal acceleration remainder as a separate input to braking.

At 16462 R000 is X3355.75/Y123, raw X speed40, horizontal force232. It coasts at the cap through 16490 at X3425.75/Y87, with force still232. The rising arc has facing left and rightward movement after the stock 16461 preparation. In `X_Physics` and `ImposeFriction` this combination doubles the normal running friction of 228. A Right input while airborne should change the force by 456 modulo 256 while the integer speed remains capped. Twenty-seven later coast updates and four earlier ones provide a prediction of 32 available classes with the same rounded movement. Confirm that coverage and the pose in actual emulator observations. Inherited earlier collisions, transition into the second jump, and any departure from the cap can invalidate the simple force calculation.

At 16514 R000 is only 1/8 pixel before the next camera pixel. At 16548 it is X3407.375/Y80, 2.4375 pixels to the right of the latest eligible X3404.9375 in the pipe mouth. Earlier camera load is diagnostic. A time candidate must latch with destination 2/0 by 16548 and reach playable water by 16718. Full verification uses the original-start pinned FCEUX displayed axe endpoint and ending.

## Fixed pilot

- Branch from the full R000 movie after 16395. For class index `n=0..31`, add Right to the first min(`n`, 27) inputs of 16463–16489, preserving A. For indices 28–31 add Right also to the first `n-27` inputs of 16396–16399, preserving A. Controller 2 and original commands are inherited.
- Run 31 phase-only edited histories with the stock turn and stock pipe entry. Also request Down alone on 16548 for all 32 phase indices, with the initial Left brake extended back to 16490, inherited from 16491, or delayed until 16492. The original 16549 Down input remains in every case. The three first-brake schedules and one early-contact request each change fewer than three steering rows. No other inputs are edited.
- The 127 changed histories and one restored baseline end at 16738. The update ceiling is 60,642 including the original prefix and comparison. Observe integer and fractional X, horizontal force, speed, relative camera, load, and actual mouth entry. Compare the phase-only cases before braking and keep earlier leading states for a separately defined return family if they qualify.

Source anchors in verified PRG0 are `PlayerPhysicsSub`, `X_Physics`, `ImposeFriction`, `MoveObjectHorizontally`, `ScrollHandler`, `ParseRow0e` and `HandlePipeEntry`. The exact configurations and exhaustive outputs stay under ignored `local/experiments/E084/`.

```sh
python3 experiments/E084-eight-four-turn-force/pilot.py
python3 scripts/try_inputs_v2.py --config local/experiments/E084/generated/pilot.json \
  --out local/experiments/E084/pilot-001 --timeout 240
```

## Results

The 127 changed histories and restoration control completed. At 16489 all 32 predicted force classes are present at raw speed40 and Y83. Twenty-eight classes retain the exact stock X3423.25. The four with Right on the earlier coast are 3/16 pixel behind by the second jump. Thirty-seven changed histories load water. The earliest tested load is 16510, from braking one frame late. The extra rightward travel still pushes those routes farther from the return mouth. One phase-only history ties water on 16719. No changed route enters before 16549.

## Couple the approach phase with the grounded skid

The stock pose is grounded and still moving right on 16501, then presses LR on 16502 before its turn jump. This LR update advances X and changes facing before airborne braking. A one-frame-later initial brake can load water early but travels too far right. A different grounded input on 16502 can pair that offset with a faster leftward reversal. The four options select Left, Left+B, Left+Right+B, or B alone. Preserve the original jump at 16503, the original return jump, and both 16548 and 16549 Down requests.

Run exactly 384 new histories across the 32 phase indices, the three initial brake times, and four skid inputs. This adds 148,793 updates at most including the same original prefix and restoration control. Observe the actual Y128 grounding, the resulting horizontal sign and the destination load separately from the leftward pipe entry. A lead earns a bounded continuation only if its leftward approach or actual pipe latch improves on the measured stock gate.

```sh
python3 experiments/E084-eight-four-turn-force/skid.py
python3 scripts/try_inputs_v2.py --config local/experiments/E084/generated/skid.json \
  --out local/experiments/E084/skid-001 --timeout 240
```

All 384 follow-up histories finished. Thirty-five changed histories load water, with the earliest again on 16510. At the 16548 deadline the closest loaded and grounded history reaches X3407.5/Y80 on Down, 2.5625 pixels outside the latest subpixel of the mouth. The 511 changed trials produce one native water tie in the pilot and no earlier arrival. Neither the faster camera load nor the changed skid qualified for a return repair.

Replay the [phase-09 tie](candidates/force-phase-tie.fm2) from the original start in pinned FCEUX to verify the added Right inputs, the measured force difference and the downstream timing. Its exact SHA-256 is `a21b76a3a08b76047bfcea2e4a29ba044f6ebe1b83ad3e8742427989afffbd69`.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py \
  --movie experiments/E084-eight-four-turn-force/candidates/force-phase-tie.fm2 \
  --limit 19000 --out local/experiments/E084/fceux-tie
```

Pinned FCEUX confirms the altered force and all 187 shared checkpoint fields. The movie reaches playable water on 16719, the internal axe on 17867, the displayed axe endpoint on 17868 and the ending on 18757. Its calibrated endpoint images match R000 byte for byte.

## Shorten the intermediate turn jump

The closest earlier-loading native approach is phase27 with the one-frame-later initial brake. On 16548 it is X3409.625/Y80 with effective Down and needs another 4.6875 pixels to enter. Phases31/04/08 provide comparable loaded heights and force variants. The stock phase09 tie is a control branch and phase00 exercises the earliest destination load. These are six fixed native prefixes beginning at the same original R000 start.

Change the five-update turn A hold on 16503 to one through four updates. Use no grounded boost or hold Left+B from 16524/26/28/30/32 through the second-to-last update before the return jump. Use Right on the update before the jump. Try the six-update return jump on 16532–16535. Keep Down on 16548 and 16549. This tests whether an earlier supporting floor and faster leftward run can recover the measured return deficit. Record actual load, return landing, pipe entry and playable water. The limits are 528 trials, one direct baseline, one restoration control, and 198,185 frame advances.

```sh
python3 experiments/E084-eight-four-turn-force/short_hop.py
python3 scripts/try_inputs_v2.py --config local/experiments/E084/generated/short-hop.json \
  --out local/experiments/E084/short-hop-001 --timeout 240
```

All 528 shorter-hop histories loaded water. None latched the pipe or reached water control with the tested suffix. The earliest loaded, grounded return with at least raw 25 to the left is on 16532, matching the stock timing. The closest at the 16548 Down check reaches X3408/Y80, 3.0625 pixels short. This closes the tested shortcut to an earlier return jump. Across all three batches, the best measured pipe and playable water remain 16549 and 16719. The displayed finish remains 17868.

`python3 experiments/E084-eight-four-turn-force/catalog.py` reproduces the [compact evidence](evidence.json) from the local-only recordings.
