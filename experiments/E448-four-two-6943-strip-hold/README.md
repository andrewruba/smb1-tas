# E448 · Check the exact frame-6943 4-2 strip hold at camera X745

R000 is the full-run reference. An ordinary earlier source line
needs X911.625, raw 40 and at least 132 integer camera pixels on
6982, then a correct 47/0 source pipe by 7160, World 8 entry by
7710 and playable 8-1 by 7912. Full-run scoring uses the calibrated
displayed axe from power-on.

E423's earliest relaxed lead opens a running A11 jump on 6927.
On 6943 the deep Y118 foot can reset at camera X745. Its favorable
contact sequence projects X864.875 on the last side correction,
6951. The phase ceiling for the family is 131.875 held pixels.
That value grants an acceleration phase and is an upper bound.
E444 tests the actual nearby 6925 and 6926 launches. The 6927
launch has one further grounded preparation update and has had
no exact controller-opening comparison at camera X745.

## Bounded controller comparison

1. Authenticate the pinned E130 fast-descent pose after 6921
   at X810.5625/Y176, raw and cached 40, camera X698. Use E215's
   original NES cap-coast prefixes for the 64 four-aligned force
   phases. Reproduce the E416 source and full-RAM controls and
   check E423's larger loaded terrain, including the floor and the
   X864 strip. The checked source order moves Mario and scrolls
   before the foot and side probes. `ImpedePlayerMove` retains
   facing, moving direction and acceleration force when it resets
   horizontal speed and holds the camera for 16 updates.
2. Use E444's exact opening transitions from 6922 for the one
   running A11 launch on 6927. Keep the exact 6943 first descending
   west reset at camera X745 and retain a real controller history
   for each distinct motion state. Compare stock force 72 first,
   then up to 63 controller-supported alternate phases in groups
   of up to eight. Use the E416 exact carry and at most one fresh
   lower-floor jump, ending at timer 1. Track fractional held
   X minus camera and projected 6982 X. Allow up to 16 million
   exact movement checks, 160,000 states per layer and 150 seconds.
   Split an interrupted width-limited cohort where time permits,
   and report the specific completed forces if a limit is reached.
3. For the stock leader and the strongest distinct alternate
   lead at or above 131 held pixels, replay the actual controller
   masks through 6982 with Right+B after the hold. If a leader's
   projected bridge pace reaches the gate, also try the measured
   E130 shore-jump input timed at the new grounded approach.
   Record actual camera separation and raw speed independently of
   the projection. Replay up to six changed movies and one restored
   control. Pin up to two useful measured results in original-start
   FCEUX. A true advance in held position can be retained as a local
   gain. A verified joint bridge pass earns the source and World 8
   check. Preserve simultaneous direction pairs, both FM2 command
   and controller 2 rows, and the original movie outside edits.

Keep generated movies and exhaustive output in ignored
`local/experiments/E448/`.

## Bounded lower-floor continuation

When the first comparison produces the same held X for the stock
and alternate force, check whether the last few ground updates can
carry more of the model's running pace. The measured floor hold on
6966 leaves raw speed 24 and 16 updates to the bridge. While still
on the lower floor, test a single Left or Left+B on 6968–6971 and
a fresh Right+B+A on the next update, held for 1, 4 or 6 updates.
The turn can face Mario backward without reversing horizontal
motion. A fresh jump with cached speed at least 25 can then use
the doubled running adder without the slower airborne cap. Compare
both original leaders with at most 48 changed movies and 15,000
native advances. Score actual bridge X and raw speed, and record
the camera and height. Pin the best measured carry if it improves
the otherwise matched Right+B control. These changes begin after
the held camera sample, so retain the first hold as a separate
measurement.

## Results

The exact comparison completed force 72 and six alternate four-aligned
phases, 4, 36, 68, 100, 132 and 164. It retains **34,461** distinct
first-foot movement states. The eight- and four-phase cohorts hit the
layer limit and completed in pairs except for 196 and 228, which
reached the movement cap before finishing. In total, 57 of the 64
recorded phase roots remain incomplete. The movement budget counter
records 16,000,003 requests, including the final rejected batch.

The stock and alternate leaders both hit the first foot on **6943**
at X856.9375/Y118 and camera X745. Both reach **X876.75/Y176** at
raw 24 on **6966**, leaving 131.75 fractional pixels with the timer
at 1. The native replays produce the same held observations and
their unchanged controls match 46 pinned E130 samples per batch.
All six first-pass tails reach X908.3125 at raw 38 on 6982, at 131
integer pixels of separation.

The [retained movie](candidates/alternate-6969-no-b-a1.fm2) uses the
force-4 opening and two late row changes relative to its matched
Right+B continuation. Left without B on **6969** sets a backward
facing while preserving eastward raw 25. A single Right+B+A update
on **6970** launches above the floor with doubled running friction.
The earliest positive position difference is on 6973, and raw 40
arrives on **6978**. On 6982 the movie reaches **X910.625/Y150 at raw
40**, exactly **37/16 pixels** ahead of the matched Right+B control.
It keeps 131 integer camera pixels and falls one X pixel short of
the bridge gate. None of the 48 turn variants earns a source test.

The two original-start FCEUX movies each agree with all 40 sampled
native states from the first reset through 6982. Their input histories
and full sampled state match through 6968. The gain is local to the
late 6943 route. The observed camera hold and the verified World 8
timing remain unchanged.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Run the model and replay commands in a fresh local output directory.
With the local receipts available, the final command alone regenerates
the compact report.

```sh
set -o pipefail
experiment=experiments/E448-four-two-6943-strip-hold
out=local/experiments/E448
python3 -B "$experiment/late_hold.py" model
python3 -B "$experiment/late_hold.py" replay
python3 -B "$experiment/late_hold.py" replay-tail
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
verify=experiments/E105-eight-four-nearer-fish/verify.py
python3 -B "$verify" --movie "$out/native/candidates/alternate.fm2" \
  --out "$out/pin-alternate" --start 6921 --end 6982
python3 -B "$verify" --movie "$out/native-tail/candidates/alternate-6969-no-b-a1.fm2" \
  --out "$out/pin-alternate-6969-no-b-a1" --start 6921 --end 6982
python3 -B "$experiment/late_hold.py" report | diff -u "$experiment/evidence.json" -
```
