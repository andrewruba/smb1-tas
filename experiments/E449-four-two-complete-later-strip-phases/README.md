# E449 · Complete the later 4-2 strip force phases

R000 is the full-run reference. At frame 6921 the E130 thin-strip
movie has Mario at X810.5625/Y176, raw and cached speed 40, camera
X698 and no side hold. The E215 controller prefixes preserve that
position and supply all 64 acceleration force values divisible by
four. E444 reaches 33 values for the 6941 first reset and nine for
6942. Both exact routes reach 131.75 held camera pixels but need
132 and at least X911.625 at raw speed 40 on 6982.

The verified `LRAir` skips `ImposeFriction` while Mario coasts.
Different airborne force values can change a later foot-correction
position or how fast Mario accelerates after the last inward stop.
Test the remaining phases with the same A11 vertical profiles and
stock foreground, `ScrollHandler`, `DoFootCheck` and
`ImpedePlayerMove` order as E416/E444.

## Bounds

1. Verify the pinned E130 starting observation and E215's playable
   force prefixes. Rebuild the prior E444 contact sets from its
   completed controller groups. Check their exact union sizes for
   cameras X744–746 against E444's receipts. Use the existing exact
   movement transitions and the same contact keys. Store X apart
   from movement while advancing the opening and cache the finite
   movement and contact responses to shorten duplicate work.
2. Complete missing phases on first reset 6941, then on 6942.
   Compare groups of up to 16 forces with up to 360,000 opening
   states and 160,000 carry states. Split a group if the opening
   exceeds its width. Deduplicate complete contact states against
   the prior same-date union and all new completed groups. Use up
   to 120 million movement and bound checks over 360 seconds.
   Record incomplete groups and their work. Compare held separation
   in sixteenths and the independent 6982 pace bound.
3. Use at most eight new native FM2 tapes from the 6941 groups and
   four from 6942, plus same-date prior comparison tapes and the
   restored E130 baseline, all through 6982 within 14,000 NES
   advances. Preserve controller 2, FM2 commands and simultaneous
   directions. Rank gain by actual held and bridge RAM. A positive
   retained movement or camera gain earns pinned FCEUX from
   power-on for the changed tape and its same-date control. A real
   132-pixel bridge pass earns a separate continuation through
   source entry on 7160, World 8 entry on 7710, playable 8-1 on
   7912 and calibrated final timing.

Keep bulk model and emulator output under `local/experiments/E449/`.

## Post-hold controller comparison

The E444 matched movies still face right at raw 24 on their last held
update. A short left-prepared jump carried an acceleration gain on the
earlier E441 route. Test that preparation on both measured later holds.
Keep both exact movies through their last held update. Try one Left+B
on each of the next seven updates. On the following update start a
Right+B+A jump with A held for 1, 2, 4, 6, 8, 10 or 12 updates, up to
the 6982 horizon. Keep the original rightward inputs outside those
changes. Use at most 98 distinct changed tapes plus the two same-date
controls in 22,000 NES advances. Score camera and X at the same
checkpoint, including Y and raw speed. An actual 132-pixel bridge pass
earns the downstream checks above. Pin the best live gain and its
same-date control in FCEUX through 6982. This suffix comparison
shares the held state with each matched control.

## Results

Both dates now cover all 64 reachable forces. The optimized opening
reproduces every complete E444 cohort by camera and the combined
prior contact counts. A separate check compares the literal contact
keys and input paths with E416 on the original force and a new
native-checked force for each date, matching all 86,071 paths. The model comparison uses
48,142,364 movement and bound checks, including 17,529,886 opening
checks to reconstruct the prior unions. The peak is 313,354 opening
states and 35,392 carry states.

| First reset | Additional forces | Additional contacts at X744 / X745 / X746 | Best held separation |
| --- | ---: | --- | ---: |
| 6941 | 31 | 7,241 / 3,127 / 391 | 131.75 |
| 6942 | 55 | 54,563 / 32,911 / 5,936 | 131.75 |

Four new controller tapes and both same-date E444 comparisons
run through 6982. The native batch uses 7,906 updates including
the restored comparison and agrees with the pinned E130 control
on all 46 overlapping observations. Every new tape reaches the
modeled camera hold and ties the corresponding E444 held X.

| First reset | Force on 6921 | Held X / camera | X / raw speed on 6982 | X gain against E444 |
| --- | ---: | --- | --- | ---: |
| 6941 | 116 | X876.75 / 745 | X913.3125 / 40 | 0/16 |
| 6942 | 20 | X876.75 / 745 | X910.875 / 39 | 0/16 |
| 6942 | 80 | X876.75 / 745 | X910.875 / 39 | 0/16 |
| 6942 | 172 | X876.75 / 745 | X910.75 / 39 | −2/16 |

All four have 131 integer camera pixels at the bridge. These two
fixed A11 launch profiles remain 1/4 pixel short at the held
boundary. None of the checked controller tapes improves its
matching held or bridge position, so no new original-start timing
trial qualifies. This closes the missing force coverage for these
two exact profiles.

### Post-hold results

The 97 distinct changed suffixes and two same-date controls complete
in 20,182 NES updates including the restored comparison. All 46
available E130 control snapshots match pinned FCEUX, and each
changed tape matches its same-date control through the last held
observation.

- For the 6941 first reset, Left+B on 6967 and a one-update
  Right+B+A jump on 6968 gains **37/16 pixels**. The measured bridge
  position is **X915.625/Y154** at raw 40 and a 131-pixel camera gap.
- For the 6942 first reset, Left+B on 6968 and a one-update
  Right+B+A jump on 6969 gains **36/16 pixels**. The measured bridge
  position is X913.125/Y151 at raw 40 and the same 131-pixel gap.

Pinned original-start FCEUX matches all 46 native samples for both
the [37/16-pixel tape](candidates/later-strip-jump.fm2) and its
same-date control.

The comparison earns local movement gains on both later routes.
The camera still trails the 132-pixel requirement by one integer
pixel, so the source and World 8 continuation remains unmeasured.

[Force evidence](evidence.json) · [Suffix evidence](evidence-after-hold.json) · [Result rows](results.csv)

Use a fresh local E449 directory for the model and both native
batches. With the saved observations, the `report` actions regenerate
the compact evidence.

```sh
set -o pipefail
experiment=experiments/E449-four-two-complete-later-strip-phases
python3 -B "$experiment/remaining.py"
python3 -B "$experiment/remaining.py" --check-opener
python3 -B "$experiment/replay.py" native
python3 -B "$experiment/replay.py" report | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/suffix.py" native
python3 -B "$experiment/suffix.py" pin
python3 -B "$experiment/suffix.py" report | diff -u "$experiment/evidence-after-hold.json" -
```
