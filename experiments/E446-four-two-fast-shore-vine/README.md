# E446 · Bump the 4-2 vine from the fast shore approach

R000 is the full-run reference. The pinned E441 fast-shore movie
carries 15/16 extra pixel toward the source at camera gap 131.
Its lift support ends after 7009 and it runs below the X1024 vine.
The source-side X1352 plant is active by 7070. E428 verifies a
vine contact and plant suppression on the later lift phase of
E311, using jump dates 7011–7013. A fresh lift jump at the earlier
E441 support could change the X1352 allocation while preserving
its complete horizontal lead for the E445 near-pipe continuation.
[E441 fast-shore movie](../E441-four-two-west-lift-contact/candidates/lift-fast-shore.fm2)

## Starting point and bounds

Branch after 7006 of the pinned E441 movie. Mario is grounded
on the descending lift at X977.75/Y154, raw 40, camera X846 and
destination 47/0. Use the complete original state, including lift
phase, the vertical fraction and all enemy slots. The preceding
controller row releases A. `CheckForJumping` chooses its running
arc. `BlockBufferColli_Head` samples small Mario at X+8 and Y+18.
`HeadChk`, `PlayerHeadCollision` and `VineBlock` can start the
vine on an ascending block overlap. This places the vine in the
special object slot, with potential effects on the allocation
observed in E428. Ordinary running movement preserves X at capped
speed unless a contact changes it. Measure both effects in gameplay.

1. Generate one new A hold on each of 7007–7010 for 1, 2, 4, 6,
   8, 10, 12, 16, 20, 24 or 32 updates. Keep Right+B underneath
   and preserve all other inputs, both ports and all FM2 commands.
   Each changed row must lie before 7044, where E445 branches.
   Run at most 44 changed histories and 12,000 native updates
   through 7085. The unchanged restored control must match pinned
   FCEUX at every sampled frame. Read vine activation and growth,
   live Y176 shore support, retained X and raw speed through 7044,
   camera separation, the X1352 plant and enemy record offset.
2. A true vine bump with live grounded Y176 and at least
   X1072.75/raw40/gap131 on 7044 earns one pinned original-start
   FCEUX replay through 7085 and an FM2 for the independent E445
   continuation. Preserve a distinct useful actor state if actual
   allocation differs. An earlier source latch, correct 47/0
   descent, World 8 pipe and playable 8-1 still require their own
   measured continuation. A full-run improvement needs calibration
   at the displayed axe. Keep bulk output under `local/experiments/E446/`.

## Earlier coin-brick clearance follow-up

The first batch sees the X1008/Y128 coin brick interrupt the
longest 7007 jump. Between 7015 and 7016 its original `$5f`
metatile changes to `$23`; Mario goes from X1000.25/Y114 and
raw 40 to X1001.75/Y111 with raw zero and side timer 16.
The vine is the distinct `$5b` tile at X1024/Y80. Starting the
full-speed jump one or two lift updates earlier gives it extra
height at the first block column. The head must pass above Y128
before the coin-brick bump, then reach Y80–95 at the vine while
still rising. The actual small-player Y sample is player Y+18.

Branch on 7004 of the same pinned movie at X972.75/Y153, raw 40,
camera X841 and lift support. Test fresh A on 7005 and 7006 with
holds of 1, 4, 8, 12, 16, 20, 24, 28 or 32 updates. Use the same
Right+B continuation and the existing 7085 horizon. Allow at
most 18 changed movies and 10,000 native advances. Preserve separate
receipts and use the original vine, grounded shore, pace and plant
criteria for a pinned survivor. Keep the newly tested window in
`local/experiments/E446/early/`.

## Results

The four original dates complete 44 changed movies in 10,640 NES
updates. The restored control matches all 80 overlapping pinned RAM
samples. All 44 eventually land on the shore. Twenty-seven keep
the whole running X line through 7044, and the X1352 plant appears
on 7065 in all 27 of those movies. No vine activates. A2 on 7010
gives the closest full-speed approach below the vine, passing
X1017.75/Y129 on 7022 while descending. The A32 test from 7007
confirms the coin-brick bump and speed reset described above.

The two earlier dates complete all 18 movies in 8,624 NES updates.
The restored control matches all 82 original-start RAM samples.
Three 7005 jumps held for **24, 28 or 32** updates clear the coin
brick and bump the vine. The A24 movie first passes X1000.25/Y106
on 7015 and X1002.75/Y103 on 7016, both at raw 40. The coin brick
stays `$5f`. The actual vine appears in slot 5 at X1024 on **7027**
when Mario is **X1030.25/Y77**. The later vine child uses an
ordinary slot, raising the ordinary occupation from four to five
at the next plant check.

The three movies retain **15/16 pixel** over the original E130
thin-strip movement line and preserve every E441 capped X sample
through 7056. All remain airborne at 7044, so the original
grounded-at-7044 gate has zero matches. They first land on the
shore on **7055** at **X1100.25/Y176/raw40/gap131** and are grounded
at **X1102.75/Y176** on 7056. That precedes the first E445 near-pipe
jump on 7057. Keep the shortest of the equivalent A holds as a
controller-backed start for that later test.

At 7065, the chosen movie and unchanged control both reach
X1125.25 and camera X994. The control allocates the X1352 plant.
The changed movie instead has all five ordinary slots occupied,
and the source plant stays absent through 7085. This characterizes
allocation at equal camera position. The inherited 7045 A hold still
causes a near-pipe collision on 7071, when Mario falls to raw zero
at X1139.25/Y140. The current movie measures the lift-to-shore and
plant setup. It does not reach the source latch within this horizon.

Pinned original-start FCEUX reproduces all 82 samples of the A24
movie, which adds A only on **7005–7028**. The first minimal Qt
start times out before writing any samples. The same movie completes
under offscreen Qt. The earlier start and original four dates are
retained in separate compact receipts. [A24 movie](candidates/fast-shore-vine.fm2)

```sh
set -o pipefail
experiment=experiments/E446-four-two-fast-shore-vine
python3 -B "$experiment/vine.py" | diff -u "$experiment/evidence-initial.json" -
python3 -B "$experiment/vine.py" --early | diff -u "$experiment/evidence-early.json" -
```

[Four-date evidence](evidence-initial.json) ·
[Earlier jump evidence](evidence-early.json) · [Result rows](results.csv)
