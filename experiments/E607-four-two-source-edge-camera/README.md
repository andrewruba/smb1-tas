# E607 · Keep the 4-2 camera one column farther west at the source edge

R000 is the timing reference. The E603 rehop reaches
X1342.6875 at camera X1210 on the last held update,
5/16 pixel short of gap 133. It enters correctly on
7167. E593 and E599 select body contacts whose right
foot still overlaps the pipe after the side correction.
The stock foot routine sets grounded before the side
probe. A provisional X in 1332–1332.9375 can set the same
Y144 support and leave the camera at X1209, then finish
at X1331–1331.9375. If A alone takes off on the next update,
the right side can refresh the hold from integer X1331.
A half-pixel loss of actual X could buy one whole camera
column and an earlier legal brake.

## Bounds

1. Authenticate E599's 32 actual left-facing coast phases
   from 7138, E603's pinned cache-preserving route, the
   verified code and the loaded pipe metatiles. Confirm
   `DoFootCheck`, `LandPlyr`, `ImpedePlayerMove`, and
   `ScrollHandler` order against their observations.
2. From all 32 observed phases, compare the exact dry
   directional and B effects on 7139–7145, with A released.
   Stop each first contact. Keep camera X1209 with Y144,
   raw zero, right blocked and post-probe X1331 through
   X1331.9375. Restrict to the genuine observed fast-jump
   caches. Allow 150,000 moves and 10,000 states per layer.
   Compare predicted A alone, B-only and Right+B recovery
   through the last safe held X and first source foot.
3. Use one native batch from 7055 for up to four distinct
   leading physical phases, with the archived coast prefix,
   the sixteenth-position brake and the fixed two-row
   rehop. Verify actual grounded state before the A edge,
   both corrections, camera separation and load state.
   Allow 8,500 advances through 7176. Pin the strongest
   physically improved preparation from original start.
4. From its actual clear 7147 and 7158 poses and observed
   7162 foot, use E603's dry model to compare safe zero-scroll
   entries through 7167, with two million moves and 150,000
   states per layer per comparison. Separate first held gap,
   actual 47/0 latch, and intended room. Pin one advancing
   or otherwise useful latch through all descent updates.
   A true timing candidate requires the intended source by
   7160, World 8 by 7710, playable 8-1 by 7912 and the
   calibrated original-start displayed axe.

Preserve both ports, FM2 commands and opposing directions.
Keep full outputs in ignored `local/experiments/E607/`.

### Compare the entire edge set for 7166

After the prescribed A and B rows, unite every modeled
clear 7147 state reached from the observed approaches.
Retain a controller recipe for each distinct state. Screen
all ordinary dry inputs for zero-scroll Down by 7166,
requiring the 7162 source foot and using E603's optimistic
pace prune. This checks the brake across the entire edge set,
including preparations with a lower position and different
force. Allow two million moves and 150,000 states per layer.
Any earlier candidate earns one combined native replay and
original-start split check through the intended room.

## Results

The 32 archived left-facing approaches yield **356** distinct
Y144 edge states in **76,266** ordered movement checks. Four
selected paths verify in the native harness, using 7,781
advances. All four keep gap 133 through the first Y128 foot.

The [strongest edge replay](candidates/west-camera-body-edge.fm2)
uses 28 capped coasts and a seven-row brake beginning on
7139. On **7145** it finishes at **X1331.9375/Y144**,
raw zero, cache 38, force 252 and camera **X1209**.
Both feet in that snapshot are west of the pipe. The
previous foot probe has already set grounded, so A alone
starts a jump on 7146. The side probe refreshes the timer
and pushes Mario to X1330.9375/Y139. B alone then retains
the cache and the following Right+B advances east. It
matches all 39 original-start FCEUX RAM samples.

| Checkpoint | E603 cache-preserving route | E607 edge route |
| --- | ---: | ---: |
| X at last held update, 7161 | 1342.6875 | 1342.1875 |
| Camera on 7161 | 1210 | **1209** |
| Separation on 7161 | 132 | **133** |
| First dry Y128 foot | 7162 at X1344.1875 | 7162 at X1343.6875 |
| Camera at first dry foot | 1212 | **1210** |

The four dry-brake comparisons take 290,336 moves.
The [retained entry](candidates/west-camera-source-entry.fm2)
matches 100 native RAM samples and enters on **7167 at
X1348.9375**, raw 15, camera **X1215** and saved scroll 0.
It keeps 47/0 through descent and reaches the intended
room on **7242**. It ties E603's entry with one extra camera
pixel in reserve. It is six updates behind the fastest
verified source route.

All 356 projected clear states complete the joint 7166
screen in **140,858** moves. The largest layer holds 3,505
states. No dry input sequence through the fixed 7162
foot reaches a zero-scroll entry by 7166. No earlier
frame rule is verified.

[Contact and entry evidence](evidence.json) · [Native results](results.csv) ·
[Complete 7166 screen](all-edges.json)

```sh
set -o pipefail
experiment=experiments/E607-four-two-source-edge-camera
python3 -B "$experiment/source_edge.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/source_edge.py" --csv | diff -u "$experiment/results.csv" -
python3 -B "$experiment/all_edges.py" --play | diff -u "$experiment/all-edges.json" -
```
