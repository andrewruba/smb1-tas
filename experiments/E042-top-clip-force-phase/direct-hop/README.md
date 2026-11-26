# E042 earlier landing after the Goombas — defined before trials

Seven fixed histories from the complete `k6-h12-rba1` recovery movie, branch
after6843 through8000. One inherited noop plus first-jump starts6853/6854/6855,
held1/3 frames. For those six cases, clear **only A** on6848–6884 and insert the
new hold. Preserve all other buttons, every other row, commands, controller2,
header, original-start prefix and full suffix. No trials have run. Root reviews,
commits and gives GO before execution. Bounds are in [plan.json](plan.json).

The parent reaches6843 atX606.8125/Y112/raw40, camera494,47.875px ahead of E017.
Its inherited A6848–6850 hits a ceiling brick6857, then stomps Goombas in slots0
and2 on6867 and6883. The exact state0→4, collision0→1, stomp-chain and vertical
speed changes are preserved in the preceding geometry evidence. The middle
Goomba stays alive. A6875 is pressed airborne and does not start another jump.
The two bounces postpone the next ground contact to6900/X749.3125, leaving a
short window before dropping into the first gap6907 and hitting its far side6916.

Loaded snapshots establish continuous floor atY144 throughX767, a gapX768–799,
then solid C0 support atX800–831/Y144. Ceiling blocks start atY80 and continue
throughX767. Three live Goombas occupy the otherwise continuous floor, so simply
omitting the first hop is not assumed safe. The selected later starts are still
on that support with all three enemies ahead. Their descent may meet the middle
Goomba near6871–6873 while passing above the first and third, potentially grounding
around6889–6891/X721–727. The independent source audit predicts hold3
landings6889/6890/6891 for starts6853/6854/6855; enemy collision is eligible on
odd movie frames in this recorded phase. Grounding6891 remains useful because
fresh A6892 is possible. These are source/geometry predictions; actual
enemy contacts and grounding decide it.

Small Mario's corrected probes are head(X+8,Y+18), feet(X+3/+12,Y+32), and
sides(X+2/+13,Y+24). Thus a future descending contact at the far face needs
Y117–119 when the right foot reaches column800 at integerX788. The earlier
grounding would permit a fresh jump before the current6900 landing, potentially
avoiding a horizontal braking cost. **No gap-jump or camera-repair inputs are
included in these seven histories.** Relevant verified branches are
`prg.asm`4910–5048,10623–10702,11132–11143 and12295–12359.

The primary gate is an earlier normal grounded state after enemy passage with
no X loss at the same frame. Record speed, fractional X, camera separation,
enemy slots and loaded support, preserving distinct useful states even if the
old later suffix fails. End8000 also observes actual source pipe/loading and
correct8-1 (world7/level0, mode1/task3/engine8, type1,pointer48,entrance0), which
must beat7933 for a section gain. No timing gain is claimed at definition.

The observer reuses the exact read-only worker already used for the geometry
pass. It replays the unchanged completed job with full-state restore and repeated
baseline controls; no new inputs. The old best-path trace supplies1157×51=59007
historical comparisons, with the same complete noop comparison. Full branch
RAM must equal the existing6843 snapshot; all73 baseline/noop snapshots through
6916 must match the prior path. The new job supplies584 full snapshots across
eight recorded histories, eight terminal RAM pairs and eight independently
computed target frames. Full snapshots remain ignored locally. A compact nine
frame historical extract and exact source hashes are committed here.

The previous direct-landing parent has independent FCEUX evidence. The current
recovery and proposed first-hop retimings do not; matching native source controls
does not extend that verification. Required workflow/scoring/toolchain/source
documents were read. This continues the measured early route, not the parked
late-roof investigation.

```sh
python3 experiments/E042-top-clip-force-phase/direct-hop/generate.py
python3 experiments/E042-top-clip-force-phase/direct-hop/check_definition.py
# After the definition is committed and root gives GO:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/direct-recovery/candidates/k6-h12-rba1.fm2 --config experiments/E042-top-clip-force-phase/direct-hop/config.json --out local/experiments/E042/direct-hop-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/direct-hop/observe.py --run local/experiments/E042/direct-hop-001 --out local/experiments/E042/direct-hop-observed-001
```

Root owns git, global progress and serialized FCEUX. This definition owns only
`direct-hop/`. A useful prerequisite may earn another finite definition; it
does not automatically authorize a larger sweep or continuation.
