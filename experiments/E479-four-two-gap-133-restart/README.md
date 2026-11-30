# E479 · Bank fractional pace from the gap-133 4-2 release

R000 is the timing reference. E474's retained `gap-133-shore.fm2`
stands on the first strip at X807.8125/Y112 on 6944. Its later
east correction holds camera X680 through 6948, when Mario is
at X813.4375 with raw speed 25. The 6951 jump reaches the bridge
at X893.25/raw 40 on 6982. The 6988 tap carries the 133-pixel
gap through its far-shore landing on 7024. E476 verifies that
its running line is short of the 7160 source-pipe deadline by
9.75 pixels even before braking. A useful partial gain would
advance X in sixteenths without spending the saved camera pixel.

E474 compares a small set of single-row facing and jump-date
changes. E466 screens the earlier gap-132 floor state with a
fixed 6951 jump. The later gap-133 hold has its own force and
last held update. `X_Physics` uses the old facing to select the
friction multiplier, while `OnGroundStateSub` can change facing
for the next update. A fresh A uses the cached speed to choose
the vertical profile. That creates a tradeoff between earlier
airborne acceleration and keeping a usable height for the next
strip and shore. Use the verified PRG0 order and measure both.

## Bounds

1. Authenticate the E474 original-start inputs and archived FCEUX
   RAM on 6944–7054. Match its ordinary horizontal motion from
   grounded 6944 through running cap on 6964. From that state
   compare effective grounded direction and B inputs without A
   and fresh running A taps on 6949–6954 in the existing dry
   horizontal model. Require nonnegative movement, integer X813
   or farther east on held 6948 and running cache at least 25 at
   the first launch. Allow all effective air direction/B masks
   on the launch row, then retain Right+B through 6964. Record
   every launch date's best projected X on 6964, including
   early launches that are still below running cap. Keep separate
   candidates for the two running jump height classes (25–27
   and 28+). Scope the calculation to 100,000 distinct ground
   states per date and one million modeled updates.
2. Keep at most two leading, distinct dry preparations per
   first-hop date, preferring different vertical classes where
   admitted. Check each with a one-row Right+B+A edge tap on
   6987, 6988 or 6989. Allow at most 36 changed histories and
   12,000 native updates through 7054. Verify restored full RAM
   against E474 and measure the held gap, second-strip support,
   bridge at raw 40, and first live far shore. A tie in X can
   establish a changed useful contact; a faster carry requires
   at least the existing 133-pixel gap through the shore.
3. Verify one best genuine gain or earlier support in pinned
   FCEUX from power-on. An actual live shore at sufficient
   132+ gap and speed earns the source continuation. Only the
   correct 47/0 source by 7160, World 8 by 7710, playable 8-1
   by 7912 and an earlier calibrated axe qualify as the requested
   timing result. Keep unselected FM2s and bulk traces in ignored
   `local/experiments/E479/`. Keep controller 2, simultaneous
   directions and all original FM2 commands.

### Final correction with neighboring crest phases

E474's earlier capped coasts varied the force without changing
the position at its first stop. Cover their missing pairing
with the complete later-release movie. From 6910, clear Right
on the last one through seven crest updates ending on 6918.
Preserve the later east correction on 6933 and both E474 hops.
Read X, force and camera hold at 6924, 6933, 6944 and 6948 to
see whether an earlier fractional reversal lead survives the
last correction and restart. Compare the bridge and shore to
the same 133-gap control through 7054. Allow seven changed
movies and no more than 8,500 native updates including the
restored controls.

### Change the phase before the walking cap

The crest coasts vary force by multiples of 32. A B-only row
on the preceding raw-40 approach can reach a different
remainder class without spending X. On the ground, the
running throttle changes the full-speed force by +228;
releasing Right instead subtracts 208. With sufficient force
to avoid an integer borrow, the raw speed is still 40 and
the force difference is 76 modulo 256. In midair a B-only
row skips friction and may preserve that same horizontal cap.
The direction and vertical samples are to be checked in replay.

From 6887, compare B alone on one update in 6888–6899, before
the unchanged 6900 walking preparation. Anchor and restore
through 7054, matching every overlapping original-start sample.
If a B-only history keeps the 6910 X/Y, raw speed and facing
while changing the residue modulo 32, pair the earliest such
input with up to seven walking coasts ending on 6918. Check
the same later correction and shore gaps. Allow 12 single
edits and seven paired movies in two batches of at most
9,300 and 8,500 native updates respectively.

## Results

The floor calculation checks 591,861 movement updates. All 26
changed floor and hop movies match their dry projection on
6964. E474's 6951 tap retains the strongest running X. The next
date's best live shore trails by 5/16 pixel. The 6949 and 6950
launches can reach the shore at gap 133, with 38/16 pixels less
X on the same final update. The seven walking-cap coasts alone
reach the same final correction on 6933. Their best surviving
133-pixel shore trails by 3/16 pixel.

The earlier approach supplies a different force class. Pressing
B alone on **6888** initially spends 1/16 pixel. The changed
force on the walking setup restores that sixteenth on 6901 and
keeps the same capped X on 6910 with force 204 instead of 128.
Omitting Right while retaining B+A on **6917–6918** takes the
force on the first stop to 140 instead of 128. The 6933 east
correction and the last held X813.4375 on 6948 tie the control.
Their force bytes are 12 units higher, all the way to the final
acceleration step. On **6958** that addition reaches raw 40 one
update earlier, gaining **1/16 pixel**.

| Checkpoint | E474 X | Changed X | Raw speed, changed | Integer gap |
| --- | ---: | ---: | ---: | ---: |
| Final held update, 6948 | 813.4375 | 813.4375 | 25 | 133 |
| Running cap, 6958 | 833.25 | 833.3125 | 40 | 133 |
| Bridge, 6982 | 893.25 | 893.3125 | 40 | 133 |
| First dry shore support, 7024 | 998.25 | 998.3125 | 40 | 133 |
| Shore checkpoint, 7054 | 1073.25 | 1073.3125 | 40 | 133 |

The [retained FM2](candidates/faster-gap-133-shore.fm2) changes
only those three controller 1 rows. Original-start FCEUX matches
all 168 full RAM samples in the native play, including the gain
on every update from 6958 through 7054. Two observer startups
timed out before producing samples. A fresh original-start run
of the identical bytes from `local/experiments/E479/gain.fm2`
completed the evidence. The final four batches use 35,845 native
updates across 52 changed histories and their controls.

The improvement changes E476's uninterrupted dry cap projection
to X1338.3125 on 7160. It needs **9.6875 more pixels** even
before braking to enter the mouth at X1348. The position and
camera gain is available for composition. Source and World 8
timing remain outside the qualifying continuation.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E479-four-two-gap-133-restart
python3 -B "$experiment/restart.py" | diff -u "$experiment/evidence.json" -
```
