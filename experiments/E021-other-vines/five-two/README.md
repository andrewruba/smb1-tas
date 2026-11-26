# E021 — 5-2 vine over the gap

## Final result

Persistent placement is verified from the original reset in pinned FCEUX:
frame35635 moves X1353→1498 atY47. This passes the brick row1424..1471 and
places Mario above the gap1472..1535. Right+B then reaches the far-bank floor
at35672 (X1537.25/Y176). The teleport does not instantly cross the entire pit
or penetrate a solid wall; its useful trajectory clears the obstruction and
survives. The unchanged research parent does not activate this vine.

Nine native batches contain566 explicit entries. The high-contact controls
enter an ordinary cloud route; the later destination49 ($31)/entrance8 bytes
describe the return to5-2, not an ending. None teleports to the flag atX3200.
Blind suffix transfers stall, but18,360 separately bounded beam expansions
find a real flag ending at36336 and playable5-3 at37157. Original-start FCEUX
confirms both,231 frames later than reference36926. No R000 improvement.

Retained [gap landing](candidates/gap-landing.fm2) and
[completed level](candidates/completed-level.fm2) are verified only through
their documented observation windows. `../summarize_native.py --arm five-two`
checks this arm's grid catalog; [completion evidence](../finish/README.md)
records the separate beam and FCEUX check. The short local video is indexed
with its hash in `../verification/evidence/summary.json`. Historical plans follow.

## Starting evidence and committed families

Research parent: HappyLee/Mars608 warpless3728M, original-start SHA256
`a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
In native reference replay, 5-2 starts34846, the normal route passes vine X1360
without activating it, and 5-3 starts36926. Mario is big/fire (size0/status2).
Facing0 predicts X1498, within gap1472..1535 after brick row1424..1471/Y128.
Need an actual attachment, sufficient camera and height, and landing beyond
the hole; source calculations alone establish none of these.

First commit a diagnostic observation: branch35348/end35349, inherited noop
only (one configured entry), with original parent. The current ground/ceiling
geometry requires inspecting collision tiles before designing the approach.
E021 native worker now retains a branch RAM snapshot and screenshot for all
future runs, without modifying any game state or input. Prior manifests keep
their original worker hashes. The diagnostic does not claim a changed route.

Per-vine ceiling4096 entries from the root plan. Adaptive approach, attachment,
teleport and landing families will be specified and committed separately.

## Hidden-step approach family, before trials

The diagnostic completed with matching controls. At35348 the branch tile map
has question blocks1248..1312/Y144 and an invisible block1344/Y144 below the
vine1360/Y80. The normal movie passes underneath and appears to bump the
invisible block before35410; this is an approach hypothesis to check in the
new branch snapshot. The first step is to land on that block, not assume a
floor jump can reach the vine block directly.

Parent remains the published movie. Branch35410/end35610. One noop and
Left+B+A jumps after delay0..36 step4, held12/24/40, Left+B on all other suffix
frames:31 entries. Inspect actual block activation, first groundedY112 landing,
vine count and camera. Select a measured foothold for a separate vine-hit jump.
Cumulative 5-2 entries32 including the diagnostic. Commit before running.

## Foothold result and vine-block jump plan

The31 step entries completed. The branch confirms hidden tile1344/Y144 became
solid$23. Three timings land on it atY112. Select `step-d36-h24.fm2` from
`local/experiments/E021/five-two-step-001/candidates/`: first landing35478,
X1354/Y112, leftward speed24, A already released. A second jump must brake or
redirect enough to hit the vine block overhead.

Commit `vine` family before execution: branch35478/end35900, inherited noop,
or Right+B for delay0..20 step2, then jump for8/16/24 frames with Right+B+A,
Left+Right+B+A, or B+A, then neutral to35900.99 variants plus noop=100 entries;
cumulative132. Score actual vine spawn, attachment and height; direct/restored
baseline controls remain additional. This is preparation, not a teleport claim.

The100 first vine-jump entries produce no vine. Frame inspection shows Mario
passes left of the vine underside while rising: even delay20 has insufficient
rightward alignment at the required head height. Extend the same parent and
branch/horizon with `vine-fine`: Right+B delay20..32 step1, then Right+B+A
held12/24/40, then neutral.39 variants plus noop=40, cumulative172. This is a
specified later-alignment family, committed before running. The foothold
parent hash is `294842e56aab21e62759da60c3fa03a808b0b8d5c90e10e4d10d2c9604ffde95`.

## Vine activation and attachment plan

The40 finer entries include18 vine activations. Select `vine-d27-h12-r.fm2`
(SHA256 `505c97ffe0989429dd31090c1935420536cf98aa77bf611267b06dc9c5da2403`) from
`five-two-vine-fine-001/candidates/`. It spawns the vine35512 and lands on the
hidden block35522, later resting atX1352/Y112 with camera1299.

Commit before running `attach`: branch35600/end36000, Right+B delay0..16step2,
then A, Right+A, or Left+Right+A for8/16/24/40 frames, neutral afterward.
108 variants plus noop=109; cumulative281. The wait in the fixed prefix lets
the vine grow. Score measured contact, facing/timer and any cloud transition.

## Side approach around the used vine block

The109 attachment jumps hit the used block atY80 and never attach. The
branch collision map confirms vine tiles48/64 above solid$c4 at80. Jumping
straight underneath cannot pass this block. Commit a side-approach family:
same parent/branch35600/end36000, Left+B4/8/12/16/20frames, then jump24/40
frames, Left+A for0/4/8/12/16 of those frames and Right+A for the rest,
neutral afterward.50 variants plus noop=51, cumulative332. Aim to rise left
of the used block, then move into the vine at a real climbable tile.

## Attached height and placement family

Select `corner-d04-t04-h40.fm2` from `five-two-corner-001/candidates/`, SHA256
`6d88eb15f8852c7a948d5299d10dafe453e222c85ab25c875854842b071389d9`.
Its measured right attachment is the branch35631 state. Commit before
running: neutral, Left, neutral for three frames to clear the side timer and
prepare facing1. Then neutral0, Up1..16, Down1..24, or Up+Down2..16step2;
then one R/LR/LDR/LRUD pulse and Right+B through36150.49preparations×4
pulses plus inherited noop=197 entries; cumulative529.

The ordinary R pulse is the corresponding side-switch control. The grid
records actual placement, first active persistence, terrain landing/death,
cloud transitions and any ending, without assuming the vine remains attached
during longer preparations. `placement.py five-two` generates the exact config.

## Placement result and bounded route continuation

The197 placement entries completed. Selected `place-n00-lr.fm2` SHA256
`8dbdf11a1087c58f64644ea6983e4248659445b46a2fed8aea69cb6e33664770`
uses the observed persistent placement and reaches the far-side floor at
frame35672. Ordinary later inputs encounter further enemies/terrain, so
continue with a defined repair instead of calling a failed inherited suffix
impossible. The original reference at35472 has comparable worldX but
not identical speed/height/player state; this is a candidate transfer, not
a claim of synchronized state.

Commit `continuation.py five-two` before execution: branch35672/end37500,
copy controller1 reference rows relative to source anchor35472. Offsets-8..8 give17 suffixes plusnoop=18 entries.
Cumulative547. Score real next-level readiness/ending, with
original reset/controller2 preserved. All bulk inputs stay local.

Also commit the higher release control: same placementparent/branch35631,
horizon36150, same neutral/Left/neutral preparation, then Up18/20/24/32/48/64
and R/LR/LRUD pulse followed byRight+B.18 variants+noop=19; cumulative566
including plannedcontinuation. This deliberately tests engine1/cloud ascent
above the active-placement height range, separately from an ending.
