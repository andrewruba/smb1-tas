# E455 · Shift the plant-free 4-2 source descent by subpixel braking

Compare with R000 from the original-start E447 plant-free FM2, branching at
the exact state after 7099. The unbraked E450 Mario on frame 7109 is at
X1235.25, exactly 0.3125 pixels beyond the last column where his right side
probe misses the tall pipe. Jumping one frame later gives Y72 on that update
and stops his run. The next jump update reaches Y69 and clears the side.
Try spending a few X sixteenths to defer crossing that column for one update.
This may supply physically replayed descent states outside E450 and E454's
fixed-height ordered source geometry.

Screen one- and two-row controller changes from 7100 through 7109 with the
fresh A press on 7101, plus single changes from 7100 through 7111 with A
on 7102. Keep A held for the obstacle crossing. Allow at most 2,100 short
histories through 7112 over up to three harness batches and at most 40,000
native updates. Try each observed
clearance with a different (X, raw X speed, X force), retaining the six closest
to unbraked pace with at most 4 pixels of horizontal loss at 7112 for each
launch. For those, vary the A hold from 9 through 38 updates in a second batch
through 7163, along with unbraked 7100 holds of 25 through 44 updates. Limit
this batch to 380 histories and 35,000 native updates. Use the bounded FM2
harness and compare the restored parent against FCEUX data. Preserve original
movie commands, controller 2, and simultaneous directions.

The first grid's best high-speed brake reaches the collision at the tall pipe
with X1235.0000 before the one-pixel correction. The required threshold is
X1234.9375. Add an explicit one-sixteenth follow-up for each launch using up
to three, four or five Left+B rows from 7100 through 7111. Cap it at 900
histories and 19,000 native updates through 7112. Retain the same distance
bound and use a fresh long replay for states that clear.

Score the first source stop, camera separation, and farthest live pose
preserving destination 47/0 and camera at most X1216. A useful source
stop needs enough pace to reach the X1348 mouth by 7160. Try ordered source
geometry from up to six observed descent roots on 7146, selecting later
launches within two pixels of the parent's speed-cap line and sampling
their available Y range. Verify terrain and all 14 subsequent movement
pairs against replay before checking up to six million transitions per
root. The desired pipe latch precedes an original-start World 8 entry by
7710 and playable 8-1 by 7912. The displayed axe convention remains the
full-run timing check.

## Results

The short batches tested 2,471 changed histories, with 53,498 native
advances including restored controls. Eighty-four distinct 7101-launch
states cleared the tall pipe within the four-pixel budget. None with A on
7102 qualified. The smallest loss at 7112 was **5/16 pixel**. The
[FCEUX replay](candidates/late-tall-pipe-clearance.fm2) uses Left+B on 7100,
7101 and 7108 and holds A from 7101 through 7124. At X1234.9375/Y72 on
7109, Mario misses the blocking column by one sixteenth at raw speed 40
with no collision timer. On 7110 he crosses it at X1237.4375/Y69. From
power-on, FCEUX matched all 20 sampled native states. The resulting
source descent was still at Y120 on 7152 and landed at
X1347.4375/Y128 with camera X1216 on 7154.

The 200-history descent replay took 20,027 native advances. All 24
observed first source stops occurred on 7148, with no live 47/0 pose
at 132 camera-relative pixels in the window. The farthest camera-safe
top support was X1347.75 on 7154 from the 7100-launch, 25-update hold.
The later jump supplied new heights and kept pace within five sixteenths
of E447, while leaving the missing camera pixel unresolved.

The six ordered models covered actual 7101-launch states at X1327.4375
on 7146 with Y78 through Y139. All completed through 7160, totaling
**10,269,731** transitions. Two admitted first west stops on 7148 or 7149.
None admitted a later first stop with sufficient remaining pace, and
the farthest shallow camera-safe support was **X1347.9375** at camera
X1216. There was no qualifying mouth or timing gain in the tested
histories and geometry.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E455-four-two-descending-source-phase/descent.py \
  | diff -u experiments/E455-four-two-descending-source-phase/evidence.json -
```
