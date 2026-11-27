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
