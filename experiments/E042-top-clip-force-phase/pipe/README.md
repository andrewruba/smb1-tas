# E042 pipe brake — preserve the repaired forward lead

## Completed result

All1,730 entries and exact observations completed from commit `8e3f626`.
The run manifests record dirty=true; all19 frozen definition/dependency pins
match committed bytes. Twelve variants restore correct pipe entry7163 with
camera1216 and saved scroll0, correct warp7238 and playable8-1 at7933. There
are four such variants on k1 and eight on k2. None improves those timings.
All552 earlier source entries select the wrong area, so this family earns
no translated-suffix continuation.

All1,020 historical values,181,764 full noop/anchor values,1,328,640 geometry
values and1,732 full terminal RAM/target pairs match. The smaller forward leads
are spent restoring the pipe alignment. This is a bounded native result,
not a global impossibility or a newly verified full-run endpoint.

`candidates/k1-restored-tie.fm2` and `k2-restored-tie.fm2` preserve full successful
movies with the fewest changed rows in their respective successful groups.
`catalog.py` reconstructs all inputs, checks historical pins and provenance,
recomputes actual room/target events and validates compact evidence under
`evidence/`. Run it without arguments to check saved evidence; it never runs
gameplay. Earlier families and original verification files remain intact.

## Original definition

Defined before execution: two separate original-start parents from `ledge2/`,
branch7109/end8000. Each receives865 explicit entries: noop plus32 coast phases
×3 brake starts ×3 LR frames ×3 Down starts. Total1730 entries,1728 distinct
full movies. This was frozen and committed before root authorized execution.

Both repaired routes preserve0.125/0.3125px relative to E017 through7163.
They then enter atX1349.0625/1349.25 with saved scroll1, rather than
X1348.9375/scroll0. The entry routine calls `ScrollHandler` again, and the
repeated scroll changes the destination to pointer66/entrance8. The source
branches are `prg.asm`4165–4210 and4495–4507. The actual traces and dirty source
qualification from the preceding committed family are pinned in
[source-evidence.json](source-evidence.json). No collision-model bound is used.

Right at capped airborne speed still changes force; direction-neutral air skips
that friction update. With facing2/moving1, the doubled increment is456, or200
modulo256. Its32 phases are selected without changing the initial movement.
Braking on7152/53/54 samples before/on/after landing; LR7156/57/58 changes when
the grounded24 cap applies. This small coupling tests an observed pipe failure.
It does not imply an arbitrary global optimum.

For every tuple restore Right7110–7140, then remove **only Right** on the first
0–31 consecutive frames starting7110. Preserve A/B and all other bits in that
window. Set7146–7176 to B-only; Left+B from brake7152/53/54 through the frame
before LR7156/57/58; LR+B for that one frame; Down+B on7161/62/63 held2.
All other rows remain inherited, including the fresh A7145, original prefix,
controller2, commands, headers and complete retimed suffix. Simultaneous LR
is preserved. Each parent is replayed separately to its full branch state.

The inherited anchor is **coast5/brake7153/LR7157/Down7163**, not the older
coast2 setup. The generator proves its entire exported movie is byte-identical
to its parent, as is noop. Each anchor duplicates exactly one noop history;
the explicit count includes both. The two configs may be identical, so the
observer selects a family using config equality plus exact parent path/hash.

The unchanged bounded harness and E026 Lua observer perform full native-state
restoration, RAM/frame-counter checks and repeated-baseline controls. Ten old
frames ×51 fields per parent provide510 historical comparisons; each run has
866 terminal RAM and independently recomputed target pairs. The wrapper also
compares the complete noop and anchor traces with baseline and checks24 declared
geometry fields on7110–7141 for every explicit entry. It streams the unchanged
worker's CSV and derives exact source-pipe/correct-warp/correct8-1 events.

At7161 k2 currently hasX1347.3125/camera1215. An additional0.6875px is needed
for camera1216 before a possible zero-scroll entry7162. Observe actual scroll
and destination through loading, not just engine3. Correct warp readiness is
world3/level1/mode1/task3/engine8/type1/pointer47/entrance0 (E0177238). Correct
playable8-1 uses world7/level0/mode1/task3/engine8/type1/pointer48/entrance0 and
must beat7933. Restoring the old7163/7238 route is distinct from improving it.

Stop at this family. Retain an earlier correct-warp prefix even if inherited
warp-zone timing fails; a translated suffix would need a separate finite
definition. An earlier correct8-1 earns full-finish repair and original-start
FCEUX timing. No continuation or new trial is included automatically, and no
local or full-run saving is claimed at definition.

```sh
python3 experiments/E042-top-clip-force-phase/pipe/generate.py
python3 experiments/E042-top-clip-force-phase/pipe/check_definition.py
# After review, commit and GO; run separately for k1 and k2:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/ledge2/candidates/k1-a6983.fm2 --config experiments/E042-top-clip-force-phase/pipe/configs/k1.json --out local/experiments/E042/pipe-k1-001 --timeout 600
python3 experiments/E042-top-clip-force-phase/pipe/observe.py --run local/experiments/E042/pipe-k1-001 --out local/experiments/E042/pipe-k1-observed-001
```

Root owns git, global progress and serialized FCEUX. This definition stays
inside `pipe/` and does not combine the separate height families.
