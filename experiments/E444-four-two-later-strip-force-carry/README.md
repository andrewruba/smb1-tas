# E444 · Carry alternate force phases through the later 4-2 strip contacts

R000 is the full-run fallback at 17,868 displayed frames. The ordinary
earlier source line needs X911.625 and raw speed 40 with 132 integer
camera pixels on 6982. It then needs the correct 47/0 pipe on 7160,
World 8 pipe on 7710 and playable 8-1 on 7912. Any claimed run-time
gain needs the calibrated displayed axe from the original start.

## Starting state and hypothesis

Use the pinned E130 [thin-strip run](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
through 6921, where Mario is grounded at X810.5625/Y176, raw and
cached speed 40, camera X698 and no side hold. E215's original NES
controller prefixes span all 64 four-aligned force values at that
position. The verified `LRAir` skips `ImposeFriction` during a
directionless capped coast, so the omitted Right input can alter
landing force while preserving the starting position and height.

E438 completed all phases for the 6924 A11 launch and the first
6940 correction. E416 completed the later 6941 and 6942 camera
groups from the stock force-72 floor. The later groups have an
unchanged relative foot and side sequence, but give a separate
ground-preparation and launch window. A different force there can
change the first horizontal correction by sixteenths, or leave a
different acceleration remainder after the last inward correction.

## Bounded comparison

1. Verify the E130, E215 and E416 receipts and repeat the exact
   E416 stock-phase opening counts for both later dates. Reuse the
   same dry foreground and camera order from `ScrollHandler`,
   `DoFootCheck` and `ImpedePlayerMove`. Use the E438 controlled
   phase reconstruction that preserves the original prefix.
2. Compare running A11 launches on 6925 and 6926 only. Start with
   force values 0, 36, 68, 100, 132, 160, 164 and 228. Use all stock
   effective horizontal and B motion choices in E416. The first
   correction must be the westward Y118 foot on 6941 or 6942 at
   camera X744, X745 or X746. Merge exact opening movement and
   camera states at the same update, retaining a real controller
   path and its parent phase. Exclude contacts already carried on
   the same date and camera from force 72. Carry the rest through
   the last held update with E416's dry movement and 131-pixel
   reporting floor. A hold above 131.75 is a local gain candidate.
   The full comparison also checks X911.625 and running pace by 6982.
3. If the first cohort completes, compare the remaining 55 phases
   in deterministic force groups of up to eight, deduplicating new
   contacts against all completed groups at the same date. Allow at
   most 160,000 states per opening or carry layer and 7 million
   checks or 60 seconds for each force group per date. Use a
   combined ceiling of 80 million model checks and 180 seconds,
   reporting any unfinished phases explicitly. If a grouped opening
   exceeds the layer cap, retry the same phases in two smaller
   groups within the same total budget, counting the interrupted work.
4. Native-play one modeled leader per date if it ties or improves
   131.75 held pixels. Inherit the E130 inputs after its held
   boundary. Score actual held separation and actual bridge
   position and speed. Keep both opposite-direction masks,
   controller 2 and original commands. Allow four total native
   variants, 15,000 advances and up to two original-start pinned
   FCEUX checks for actual gains. A real bridge pass earns the
   subsequent source and World 8 continuation.

Keep generated movies and bulk output under ignored
`local/experiments/E444/`.

## Results

The exact comparison reproduces both force-72 E416 opening counts and
all six per-camera carry results. The eight alternate forces complete
for each date and add **162,035 distinct first contacts** across the
two dates. The expanded model finishes 33 of 64 force values for the
6941 contact and 9 of 64 for the 6942 contact. Time limits leave 31
and 55 values untested, respectively. The two stages complete
24,613,116 movement and bound checks, including interrupted work.
Deduplication leaves 206,541 contact states beyond the stock phase.
Both later dates still top out at a 131.75-pixel held separation.

Four changed movies replay natively through 6982 in 14,756 updates
including the restored comparisons. Each restored control matches
all 46 available original-start E130 snapshots.

| First reset | Force on 6921 | Held X / camera | X / raw speed on 6982 | Integer camera gap on 6982 |
| --- | ---: | --- | --- | ---: |
| 6941 | 72 | X876.75 / 745 | X913.3125 / 40 | 131 |
| 6941 | 0 | X876.75 / 745 | X913.25 / 40 | 131 |
| 6942 | 72 | X876.75 / 745 | X910.8125 / 39 | 131 |
| 6942 | 68 | X876.75 / 745 | **X910.875** / 39 | 131 |

The [force-68 candidate](candidates/force-68-late-bridge.fm2) uses nine
capped coasts on 6913–6921 and seven further steering changes before
the first deep foot, relative to the matched force-72 6926 launch.
Its approach peaks 19/16 pixel farther east and rejoins the control's
position on 6939. Position stays tied through the held boundary on
6965, where the alternate has four more units of acceleration force.
It reaches raw speed 29 one update earlier and retains **1/16 pixel**
from 6970 through 6982. Pinned FCEUX verifies both movies from
power-on and matches all 46 overlapping native samples for each.

This gain is specific to the later 6942 route. Its bridge checkpoint
falls 3/4 pixel short of the X threshold, with raw 39 and a 131-pixel
camera gap. The faster 6941 route clears the X and speed thresholds
with the same 131-pixel gap. Neither qualifies for a source-pipe
continuation or measures a frame-rule saving.

[Evidence](evidence.json) · [Result rows](results.csv)

Run the model and each native replay into a fresh local E444 output
folder. The expanded comparison's completed phase count depends on
the time budget. Regenerate the compact receipt from the saved
local run with the last command alone.

```sh
set -o pipefail
experiment=experiments/E444-four-two-later-strip-force-carry
out=local/experiments/E444
python3 -B "$experiment/carry_later.py"
python3 -B "$experiment/replay_later.py" replay-initial
python3 -B "$experiment/replay_later.py" replay-all
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
verify=experiments/E105-eight-four-nearer-fish/verify.py
python3 -B "$verify" --movie "$out/native-initial/candidates/launch-6926.fm2" \
  --out "$out/pin-stock-6926" --start 6921 --end 6982
python3 -B "$verify" --movie "$out/native-all/candidates/launch-6926.fm2" \
  --out "$out/pin-force-68-6926" --start 6921 --end 6982
python3 -B "$experiment/replay_later.py" report | diff -u "$experiment/evidence.json" -
```
