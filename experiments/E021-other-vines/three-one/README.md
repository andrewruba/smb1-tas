# E021 — 3-1 vine and staircase

## Final result

Persistent placement is verified from the original reset in pinned FCEUX:
frame18604 moves X2089→2234 atY35. Mario lands on the upper staircase at
18621 (X2244/Y80), then on the far-side floor at18665 (X2339.9375/Y176).
The selected setup is small Mario after ordinary enemy damage in its prefix;
it does not pass through a solid wall. The vine's fixed destination remains
well before the flag atX3200.

The six native batches contain569 explicit entries. Blind reference-suffix
transfers do not complete the level, but the separately planned controller
beam does:10,776 expansions find the flag ending at19043 and playable3-2 at
19855. Original-start FCEUX confirms both. This is643 frames later than the
research parent's19212, with no R000 improvement.

Retained [staircase placement](candidates/staircase-placement.fm2) and
[completed level](candidates/completed-level.fm2) are verified only through
their documented observation windows. `../summarize_native.py --arm three-one`
checks this arm's grid catalog; [completion evidence](../finish/README.md)
records the separate beam and FCEUX check. Historical plans follow.

## Starting evidence and committed families

Parent record R000; research setup parent is the unchanged published warpless
movie at `local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2`,
SHA256 `a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
Its legitimate original-start native replay first reaches 3-1 control at17237.
At18104 it activates the vine atX2096/Y80 while Mario isX2102/Y76, big/fire,
with rightward speed40. It never attaches before scrolling the vine away.

## Source hypothesis and objective

Facing0 placement predicts X2234, same page8, from vine column3. This can
cross the remaining part of the gap2048–2111 and reach the staircase2176–2271.
The six step tops areY192,176,160,144,128,112; X2234 lies within the staircase.
The actual flag isX3200, so this calculated placement cannot directly touch it.
A straightforward camera range1995–2087 keeps the target within camera+239
and passes the facing override at sourceX2103. These are source hypotheses,
not replayed obstacle claims. Read `SOURCE.md` for decoding and constraints.

First create an attachment with the vine still alive; then vary facing, camera,
height and continuation. A useful result requires persistent placement, actual
landing/obstacle passage and a correct later playable event. R000 does not
visit3-1; local warpless gains alone do not improve its warps category.

## Approach family, before execution

Branch18104/end18500, from the research parent. One inherited noop and20
variants: Right+B for delay0/8/16/24 frames, then Left+B for16/24/32/40/48
frames, then neutral through18500. Exact windows begin at18105; no jump,
Up/Down, Start or Select is inserted. This tests reversal/grounding, camera
progress and vine survival before an adaptive jump family. The unchanged noop
and restored direct baseline are controls, not successful setups by definition.

21 explicit entries count toward this arm's4096 ceiling. Use the unchanged
E021 native observer because the shared harness lacks detailed vine/player/
camera evidence. No game RAM/ROM writes. All inherited commands and controller2
rows stay intact; simultaneous directions will remain allowed in later families.
Root commits this plan and generator before running the family. Generate:

```sh
python3 experiments/E021-other-vines/three-one/generate.py approach --out local/experiments/E021/three-one-approach.json
python3 experiments/E021-other-vines/native/run.py --config local/experiments/E021/three-one-approach.json --movie local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2 --out local/experiments/E021/three-one-approach-001
```

No changed-controller trials have run at this plan stage. Further families
require exact parents, bounds and a separate plan commit before execution.

## Approach result and staircase return jump

All21 approach entries completed, with no vine attachment. The camera can
remain in range and vine_count2 reaches height96, but lower ground near the
vine gives limited jump height. The unchanged published route has a useful
higher foothold at18144: X2202/Y128, grounded, speed40, camera2060; A released.
The prior helper stopped after the completed approach family; root continues
from these preserved ordinary-controller observations.

Commit the next family before trials: original published parent, branch18144,
end18500. Left+B for delay0..36 step2, then Left+B+A for12/24/40 frames,
Left+B afterward.57 variants plus inherited noop=58; cumulative79. Aim for
an actual attachment from the higher stair, retain camera/height and distinguish
engine1 cloud ascent from engine8 placement. No LR pulse is inserted yet.

## Return failure and grounded jump plan

The58 stair-return trials never attach: their rightward momentum advances the
camera past the vine before reversal. This is the measured failure, not a
claim that every stair setup fails. Instead select the stable grounded
`approach-d00-h16.fm2` (SHA256 `8a11aca189fd0e191a8bc4244f12d23497838593849ffc123686e88d21f9e389`)
from the approach batch. At18500 it is X2162/Y176, stationary, camera2021,
with mature vine_count2/height96.

Commit `ground_jump` before execution: branch18500/end18850. Left+B for
delay0..32 step2, then A held32/48 frames; during that jump use Left+B for
0/8/16/24 frames and Right+B for the rest, then neutral through18850.
136 variants plus noop=137, cumulative216. This tests running jump height
and midair braking without scrolling the vine away. Score actual attachment.

## Raised-brick foothold and attachment plan

The137 grounded-jump entries do not attach, but four land on the brick roof
atY96. Select `ground-d28-h32-t00.fm2` SHA256 `c6447bb9240d664bd55878f50f1bc1d053ddd5231ba1f505caf4592d14ffafa6`,
from `three-one-ground-001/candidates/`, at18564 X2107/Y96, speed-6, A released,
camera2021. This is beside the used vine block, with enough height for a new
jump. Commit before execution: branch18564/end18900; neutral0/4/8/12frames,
then A, Left+A, Right+A, or Left+Right+A for8/16/24/40frames, neutral afterward.
64variants+noop=65; cumulative281. Measure actual attachment and cloud mode.

## Attached height and placement family

Select `attach-d08-h24-l.fm2` from `three-one-attach-001/candidates/`, SHA256
`867ff9e576cd186ae6c6caa5770b466cdfde2c3f2a6b62400f7e95a784c4eb03`.
Its measured right attachment is the branch18600 state. Commit before
running: neutral, Left, neutral for three frames to clear the side timer and
prepare facing1. Then neutral0, Up1..16, Down1..24, or Up+Down2..16step2;
then one R/LR/LDR/LRUD pulse and Right+B through19100.49preparations×4
pulses plus inherited noop=197 entries; cumulative478.

The ordinary R pulse is the corresponding side-switch control. The grid
records actual placement, first active persistence, terrain landing/death,
cloud transitions and any ending, without assuming the vine remains attached
during longer preparations. `placement.py three-one` generates the exact config.

## Placement result and bounded route continuation

The197 placement entries completed. Selected `place-n00-ldr.fm2` SHA256
`2cb86e1a8c7988c9f20cfb8fcb362d4824de8dba588efd62b288b817ac1ea74b`
uses the observed persistent placement and reaches the far-side floor at
frame18665. Ordinary later inputs encounter further enemies/terrain, so
continue with a defined repair instead of calling a failed inherited suffix
impossible. The original reference at18199 has comparable worldX but
not identical speed/height/player state; this is a candidate transfer, not
a claim of synchronized state.

Commit `continuation.py three-one` before execution: branch18665/end20100,
copy controller1 reference rows relative to source anchor18199. Offsets-4..4 give9 plain suffixes; each also has a fresh Right+B+A
jump after0/2/4 Right+B frames, held16/24/40, then resumes that copied suffix:
81 jump variants plus9 plain andnoop=91 entries. The selected setup is small
Mario after ordinary enemy damage in its long controller prefix.
Cumulative569. Score real next-level readiness/ending, with
original reset/controller2 preserved. All bulk inputs stay local.
