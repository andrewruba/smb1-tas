# E042 first-gap contact and recovery — defined before trials

Exactly eight histories from the verified earliest-ground `j6853-h3` parent,
branch after6889. Edits stop at6940; primary comparison is6940 and the original
suffix then plays unchanged through8000 with the full correct8-1 target. No
trials have run. Root reviews, commits and gives GO before execution. Exact
bounds are in [plan.json](plan.json).

The branch is X721.8125/Y112, grounded, raw/cached40, force144, facing1/moving1,
collision255, camera609, separation112.8125, Yfraction0 and Ydummy16. The earlier
hop now stomps only the middle Goomba and grounds11 frames earlier, creating
the new launch window without losing horizontal progress.

Two controls are explicit: an unchanged noop and a normal upper crossing that
adds only fresh A6901 for one frame, preserving inherited A6923. The six contact
cases are two launch phases crossed with three recovery choices:

| Phase | Grounded Left prep | Fresh jump |
| --- | --- | --- |
| H2 | Left6892 | A6893–6894 |
| H1 | Left6894 | A6895 |

Each phase gets RB after contact; Left6917–6918 then RB; or that Left pair plus
one fresh A6932. For contact cases, clear A6890–6940 except the declared pulses,
use Right by default and Left on the declared prep/flip frames. Change only
L/R/A; preserve B, U and all other bits. Assert B remains held. All remaining
rows, commands, controller2, headers and the full original-start history remain
identical to the parent. Opposite-direction inputs are not globally filtered.

Small Mario probes head(X+8,Y+18), feet(X+3/+12,Y+32) and sides(X+2/+13,Y+24).
Actual loaded geometry has floorY144 throughX767, gapX768–799, and floating C0
supportX800–831/Y144. Rows160/176/192 below it are empty; the lower floor isY208,
which supports playerY176. A foot-impede here therefore cannot assume the old
tall-column Y128 foothold.

Source arithmetic predicts the first foot-impede on6916 nearX789.25 before its
−1 correction, atY118 for H2 orY117 for H1. Grounded Left prep retains enough
cached speed for the running jump while keeping facing2. A successful impede
sets side timer16 and zeroes speed. The explicit Left6917 is needed to turn
movement negative; masked Right at raw0 does not perform that subtraction.
The second Left tests continued foot ejection. Subsequent side contacts can
refresh the timer as Mario falls past the single solid row.

For the flip cases, the unmeasured prediction is lower landing6931 atY176,
cached speed about16 and timer5. The A6932 variant would use the walking jump
category/cap24 while retaining facing2. Timer expiry/scroll resumes around6936,
with separation only about120–122. **That is short of the ordinary pipe's
132-integer-pixel requirement.** These cases measure the real contact, recovery
and partial offset; they are not expected to prove a complete route. Preserve
better observed states without silently expanding the family. Relevant source:
`prg.asm`4165–4210,4735–4802,4910–5135,11132–11281 and11547–11585.

At6940 report position, camera/separation, Y/state, signed speed, facing and
cached speed. Compare the exact same frame with E017 X801.4375, camera669,
separation132.4375, Y101/state1/raw40; saved source rows cover6889–6960. Different
heights and movement states are material. Retain the normal upper crossing and
the best useful partial contact based on these combined properties, not solely
maximum separation. Continue observing actual pipe destination and correct8-1
through8000; unchanged inherited suffix failure does not erase a useful prefix.

The observer replays the exact completed job. Its Lua worker changes only the
previous read-only RAM window to6890–6960; the checker verifies that exact delta.
The full branch6889 snapshot is also retained. Controls include56661 old trace
values, the same full noop trace comparison, the old branch snapshot and27 old
full snapshots,71 baseline/noop full pairs, all639 new snapshots, nine terminal
RAM pairs and nine independent target-frame pairs. Full native-state restoration
and repeated-baseline checks remain intact. Observation creates no new inputs.

Correct loaded warp and8-1 use the established full predicates;8-1 must beat7933
for a section gain. No later retime, alternate facing recovery, new contact or
finish extension is included. The parent has original-start FCEUX evidence;
these eight new histories are unmeasured. Required workflow/scoring/toolchain
and source documents were read, and the parked late-roof arm is not resumed.

```sh
python3 experiments/E042-top-clip-force-phase/direct-gap/generate.py
python3 experiments/E042-top-clip-force-phase/direct-gap/check_definition.py
# After root commits the frozen definition and gives GO:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/direct-hop/candidates/j6853-h3.fm2 --config experiments/E042-top-clip-force-phase/direct-gap/config.json --out local/experiments/E042/direct-gap-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/direct-gap/observe.py --run local/experiments/E042/direct-gap-001 --out local/experiments/E042/direct-gap-observed-001
```

This definition owns only `direct-gap/`; root owns git, global metadata and
serialized FCEUX, and other authors own their separate arms.
