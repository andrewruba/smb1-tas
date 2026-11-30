# E611 · Vary the first two inputs after the 4-2 source edge support

R000 is the timing reference. E607 verifies the X1209
camera edge, then fixes A alone and B alone for the next two
updates. It takes the intended source on 7167. E603 compares
the first update at the wider X1332.4375 body, with the camera
at X1210. That comparison does not vary the second input at
the same time. At E607's actual X1331.9375 body, a leftward
takeoff could keep a different velocity, while another input
can leave the camera held an extra update. Compare the actual
position, vertical phase and held gap before the dry brake.

## Bounds

1. Authenticate E607's original-start edge and the 7167
   entry, and E603's independently matched movement model.
   Confirm the Y144 foot was set before the west correction,
   the first A is fresh, and the right input starts masked.
2. From E607's real frame-7145 state, combine each horizontal
   and B mask on 7146 with each on 7147. On 7146 press A;
   independently hold or release it on 7147. Use ordinary
   Right+B thereafter. Compare at most 128 native tapes
   and 12,000 advances through 7176. Record resets, first
   Y128 support, X and gap before the camera resumes, and
   pose on the 7160 source deadline.
3. From the distinct actual 7147 states with a clear probe,
   vary ordinary dry direction and B through 7167, with A
   released. Permit the first source foot on its measured
   height and date. Charge the actual side timer before
   scrolling. Require zero saved scrolling, the real dry
   pipe mouth and camera X1216 or earlier. Give each check
   two million moves and 150,000 states per layer. Retain
   actual further X or more separation with an equally
   early valid brake. Pin at most one useful new movie
   through either the source footing or actual room on
   original-start FCEUX. Score World 8 by 7710, playable
   8-1 by 7912 and the calibrated displayed axe before
   claiming the rule.

Keep movie commands, both controllers and opposing directions.
Keep exhaustive native output under ignored `local/experiments/E611/`.

## Results

The 128 native tapes take **11,175** advances. Every first
A starts a jump from the original edge. A leftward takeoff
avoids the second correction in 64 tapes. It begins farther
east but leaves the timer expiring on 7161 and builds speed
later because the leftward velocity must turn. The strongest
case without that second correction reaches X1339.4375 on
7160, 21/16 behind the repeated-correction route, with held
gap 130. The repeated correction still reaches X1340.75 on
7160 and gap 133 on the last held update at 7161.

| Second side correction | A updates | First Y128 support | Greatest X at first support | Greatest held gap |
| --- | ---: | ---: | ---: | ---: |
| No | 1 | 7162 | 1342.125 | 130 |
| No | 2 | 7164 | 1345.125 | 130 |
| Yes | 1 | 7162 | 1343.6875 | 133 |
| Yes | 2 | 7164 | 1346.6875 | 133 |

The 128 tapes reduce to **14** distinct dry jump states
with the same terrain and actors clear. The recorder matches
280 native movement steps after the two varied inputs. The
dry comparison takes **310,357** moves. Four states admit a
zero-scroll entry, all first on **7167**; two retain the X1215
camera and two need X1216. The best matches E607's retained
7167 position at X1348.9375 and camera X1215. No change
improves the 7162 footing or earns a new original-start
candidate. The earlier pipe and frame rule remain unsaved.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E611-four-two-source-edge-jump-phases
python3 -B "$experiment/edge_jump.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/edge_jump.py" --csv | diff -u "$experiment/results.csv" -
```
