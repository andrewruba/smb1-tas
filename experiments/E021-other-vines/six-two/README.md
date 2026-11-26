# E021 — 6-2 vine across two pipes

**Verified result: the known teleport passes two real pipes and has
a valid repaired continuation, but no earlier 6-3 arrival.** The 2585 configured
entries include a new 1/8-pixel intermediate lead; the tested completion repairs
surrender that lead before a narrow floor edge. The selected repaired movie
reaches playable 6-3 at44322, tying the published research parent. Independent
original-start FCEUX [verification](../verification/README.md) confirms the
known placement and the repaired completion. This is not an R000 improvement.

## Established reference and initial plan

Parent record is R000; the separate research parent is HappyLee and Mars608's
original-start warpless movie #3728M, retained at
`local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2`, SHA256
`a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
The authors already report the 6-2 L+D+R vine technique; this is not a novelty
claim. Its unchanged native replay reaches 6-2 at 42221 and 6-3 at 44322.
At this point Mario is big/fire (size0/status2), not E020's small Mario.

The reference activates the vine at 42747. It attaches on 42810 at X1289/Y43,
facing1, camera1191, ClimbSideTimer24. Down on 42811 clears that timer and moves
to Y44. L+D+R on 42812 places Mario at X1434/Y46/facing0, camera1193; the next
frame remains X1434 while camera reaches1195. The screen clamp therefore does
not undo the observed reference placement. This is the existing published
controller sequence, not a new input-search result.

The verified source has a vine at X1296/Y80, followed by pipes X1344–1375/top176
and X1392–1423/top112. Facing0 gives X1434, beyond both; facing3 gives X1295.
The pointer is nonzero, so no E019-style page rewrite is expected. The flag is
at X3456, far beyond either target. Read-only collision/landing observations and
independent FCEUX replay are required before a stronger obstacle/ending claim.

## Contact-mask family, before trials

Use E021's committed native observer, original parent above, branch42810,
horizon44400. Replace exactly one controller1 row at42811,42812, or42813 with
each of the64 R/L/D/U/B/A combinations (Start/Select released), preserving the
original suffix, reset and controller2. Add an explicit inherited noop:193
entries. Direct/restored baseline controls are additional. Commit this definition
before execution. The first family changes the setup/trigger/detachment rows
and includes all opposite-direction combinations without normalization.

Record per-frame direction, camera, height, placement, actual landing/survival,
end routine, and first correct 6-3 readiness: world5/level2, mode1/task3/engine8,
area type1, destination45, entrance6. Compare to44322, including all subsequent
movement and ending costs. A failing inherited suffix is not proof that the
changed setup cannot be repaired. Per-vine ceiling4096 explicit entries, with
later height/camera/continuation families defined and committed before trials.
No R000 improvement can be inferred from a local warpless comparison alone.

Reproduce with fresh output paths:

```sh
python3 experiments/E021-other-vines/six-two/generate.py contact --out local/experiments/E021/six-two-contact.json
python3 experiments/E021-other-vines/native/run.py --config local/experiments/E021/six-two-contact.json --movie local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2 --out local/experiments/E021/six-two-contact-001
```

## Height and release family, before trials

The reference after42811 is left-attached atX1289/Y44, facing1, climb timer0.
Use the same original-start parent, branch42811/end43450. Before the pulse,
hold Up, Down, or neutral for0..32 frames in steps of2. Then pulse LR, LDR,
LRUD, or ordinary Right for one frame, followed by Right+B through43450.
This is3×17×4=204 variants plus inherited noop,205 entries. Delay0 duplicates
are counted as configured entries. Combined with contact, cumulative398/4096.
Commit this definition before running it.

This tests lower/higher attachment, loss or reacquisition, and the high-contact
engine1 transition as a separate effect from ordinary active traversal. The
longer horizon covers a potential cloud-area load; entering that area is not
an ending. Compare actual landing and position with the ordinary-Right controls,
and preserve successful low/high boundary cases for independent observation.
No memory values are written; all preparatory motion is controller-driven.

## Contact result

All193 explicit entries completed with matching restored baseline and inherited
noop. Twenty-five entries reach correct 6-3 at44322; none reaches it earlier.
There are97 explicit entries with a sample X>=1430 during42811–42820, including
the known route, but most altered inherited continuations do not reach6-3 by44400.
That distinction prevents a local displacement from being scored as a finish gain.

The initially written readiness predicate assumed entrance0. Inspection of the
unchanged reference and completed batch instead shows entrance6 at ordinary
6-3 readiness (destination45, X40/Y176). The analysis predicate is corrected
accordingly; no trial inputs or scoring horizon changed. Zero results under the
wrong predicate were an analysis error, not a failure of the reference movie.

## Height results and earlier-attachment plan

The205 height entries completed.127 explicit entries produce facing0/X1434;
37 enter engine1. Active-engine placements range Y32..48 and land beyond the
pipes. The high boundary `height-u14-lrud` places atY31 on42826, starts forced
auto-climb, and later follows the ordinary cloud transition. An Up16 ordinary-Right
control starts auto-climb at the same frame. Cloud travel is distinct from an
ending. Most held-Right+B continuations eventually die without repair;
the verified section comparison remains the preserved reference suffix.

Read-only branch RAM before the contact family confirms both actual pipes:
metatiles12/13 at X1344/1360,Y176 and X1392/1408,Y112, with shafts14/15 below,
and ordinary ground54 atY208 beyond. This is real obstacle geometry, unlike
E020's decorative mushroom stems.

Before trials, commit the `earlier` family. Same original-start parent,
branch42805/end42900. Choose jump42807..42812 inclusive. On jump-1, replace the
row with each of32 R/L/D/U/B combinations (A/Start/Select released). On the
jump row choose A, R+A, R+B+A or L+R+B+A; then Down atjump+1, L+D+R atjump+2,
Down atjump+3. Resume the original suffix thereafter.6×32×4=768 variants plus
noop,769 entries; cumulative1167/4096. Overlapping horizontal/vertical buttons
remain intact. The paired Down/LDR/Down sequence reproduces the known reference
when jump42810 uses A and the preceding original RB row.

This tests whether ground facing/speed/force and a one-frame earlier/later jump
can attach and release sooner while preserving the landing. First measure
actual attachment, displacement, first floor landing and X1500/X1550 progress.
The42900 horizon is screening only; a useful selected input needs a separately
committed continuation through correct6-3 readiness before any section gain.

## Earlier-contact result and falling acceleration plan

The769 earlier-contact entries completed. None crosses X1470/X1500/X1550 before
the reference's42845/42861/42881. This bounds the six sampled jump timings and
single preceding input, not all earlier approach preparations. The known setup
still gives the earliest observed floor landing within this family.

For a final short acceleration family, retain the successful reference through
42813 (including its Down on the first post-placement frame). Branch42813,
horizon42960, same original parent. Independently replace rows42814..42817 with
one of Right, Right+B, neutral, B, Left or Left+Right+B, then preserve the entire
original suffix.6^4=1296 variants, split into two parts to remain below the
harness's1000-entry limit: part0 starts with Right/Right+B/neutral, part1 with
B/Left/Left+Right+B. Each part has648 variants plus inherited noop,649 entries;
combined1298 entries, cumulative2465/4096. Generate with `fall --part 0` or
`fall --part 1`, storing configs and runs as `six-two-fall-a` / `six-two-fall-b`.
Commit before execution. These four falling frames can change horizontal force,
acceleration and fireball timing while preserving the measured fast downward
release. First score valid landing and progress through the later jumps; any
promising local lead requires a separate full section continuation. A later
failure of a fixed suffix does not establish impossibility.

## Retained evidence and movies

`results.csv` and `evidence/checkpoints.csv` summarize completed batches only.
`evidence/native-summary.json` records original manifests, hashes and controls;
`summarize.py` rechecks them before regenerating the cumulative catalog.
`evidence/terrain.csv` / `terrain.json` decode the read-only branch collision
buffer for the vine, both pipes, and the destination column.

Selected movies retain the original HappyLee/Mars608 prefix and attribution:
[published setup with extra B](candidates/published-setup-extra-b.fm2) changes
only the42812 trigger fromLDR toLDR+B and reaches6-3 at44322 in native screening;
[ordinary side control](candidates/ordinary-side-control.fm2) stops atX1378
before the tall pipe; [high cloud placement](candidates/high-cloud-placement.fm2)
places atY31 and proceeds into the ordinary cloud area. These are bounded
research selections, not improved full-run records. Root performs independent
FCEUX validation and records its horizon separately.

## Falling result and selected continuation plan

The1298 falling entries completed with matching controls.54 variants reach
X1500 and X1550 one frame earlier (42860/42880 versus42861/42881), then retain
only0.125 pixel at42960: X1750.0 versus1749.875, same Y171/engine8. Floor landing
is still42846. These leading entries have three distinct terminal RAM hashes;
this is a screening classification, not equivalence of full emulator state.

Commit a four-entry `continue` family before execution: same original parent,
branch42813/end44400; inherited noop plus exact four-row sequences R/R/R/neutral,
R/R/R/B, and R/R/RB/neutral at42814..42817, original suffix otherwise. These are
`fall-r-r-r-n`, `fall-r-r-r-b`, and `fall-r-r-rb-n`, one retained representative
of each observed leading RAM class. All movies preserve complete original-start
prefixes; no RAM state is reconstructed. Cumulative2469/4096 entries. Score
correct6-3 readiness against44322; the one-frame X crossing alone is not a gain.

The summary's placement field now requires climbing state3, so a later falling
sample atX1434 is not mislabeled as the placement event. In falling/continuation
families the actual placement occurred in their fixed prefix at42812.

## Continuation result and narrow landing repair

All three selected leading variants miss6-3 by44400. The first vertical divergence
is43046: the reference is X1964.875/Y176/state0, while the leading movie is
X1965.0/Y178/state1. The extra1/8 pixel misses a narrow floor edge, preventing
the inherited43047 jump and eventually causing a fall/death. This is a concrete
failure of the fixed continuation, not proof that the position gain is unusable.

The `repair` family uses the selected leading full movie
`local/experiments/E021/six-two-fall-a-001/candidates/fall-r-r-r-n.fm2`, SHA256
`9eca0ef0f85d8e61c5f912dac5b137ab0b79fba7d31ef72f02be87d3da0ff8ed`.
Commit before execution. Branch43006/end44400. Keep the first jump at43008 but
hold B+A for4..12 frames, then B through43025. Retiming the next jump is necessary
because the edge may be gone by43047: choose start43043..43047, Down+B+A for its
first frame then B+A for31 frames, B on other rows43043..43080. Original suffix
resumes outside those two windows.45 variants plus noop=46 entries, cumulative
2515/4096. Score a recovered landing, correct6-3 readiness and any gain against
44322; leave full-run timing unmeasured. This changes only controller rows.

## Repaired edge and downstream alignment plan

The46 repair entries do not reach6-3 by44400. However, `repair-h07-j43046`,
`repair-h11-j43046`, and `repair-h12-j43046` successfully repair the narrow
landing and jump on43046; they subsequently stall atX2482.875. Thus the original
missed edge was repairable, and the remaining fixed-suffix failure is treated
as a continuation problem rather than a proof against the leading setup.

Commit an `align` family before trials. Each of those three movies under
`six-two-repair-001/candidates/` is its own complete parent. Branch43080,
horizon44400. For each offset -4..4, replace controller1 rows43081..44400 with
that parent's controller1 rows at frame+offset. Positive offsets advance the
later input schedule; negative offsets delay it. Reset, controller2, and the
prefix through43080 stay unchanged. Add inherited noop to each nine-variant
batch:10 entries per parent,30 total, cumulative2545/4096. Zero shift is an
explicit duplicate control. Generate `align --seed 7|11|12`, with output names
`six-two-align-h07`, `six-two-align-h11`, `six-two-align-h12`.

This is a finite ordinary-input resynchronization test; no emulator state is
reconstructed. Score actual correct6-3 readiness against44322 and record where
remaining changed continuations stall. No full-run saving is presumed.

Alignment parent SHA256 values:

| Seed | Movie SHA256 |
| --- | --- |
| h07 | `ff547d1019838518bf0db5100a4ae193500f25c010283cd17080b9314295c51c` |
| h11 | `2668cf49b86f47801d54e1e378ef32442dc0fa3871acab326e5f920186f613ea` |
| h12 | `556c2a738b2418f962016b1906b6da447a1d205c07d95b7c343c51e82dae6d61` |

## Alignment result and fractional braking repair

All30 alignment entries fail to reach6-3 by44400. Zero shift remains furthest,
atX2482.875; shifting the entire later schedule does not repair its later
obstacles in these bounds.

A simpler final repair returns to the original leading `fall-r-r-r-n.fm2`
parent, SHA256 `9eca0ef0f85d8e61c5f912dac5b137ab0b79fba7d31ef72f02be87d3da0ff8ed`.
It matches the reference vertically until43046 and is only1/8 pixel ahead.
Rather than retime the jumps, test whether a brief backward input can shed that
fraction and regain full speed before the edge, preserving the original jumps.
This may restore completion while surrendering the local lead; that is not
scored as a time improvement.

Commit `brake` before trials: branch43030/end44400. At each start43032..43045,
hold Left+B for one frame, then Right+B for1,2 or3 frames, accepting only pairs
whose last edited row is<=43046. Preserve the inherited suffix otherwise.
There are39 variants plus noop=40 entries; cumulative2585/4096. The fixed
43047 jump and all prior jump heights remain unchanged. Score actual6-3
readiness against44322 and retain any valid repaired continuation. No memory
state is synthesized; the complete original-start leading movie is replayed.

## Final bounded result

The40 fractional-braking entries completed. All14 variants with exactly one
Left+B frame followed by exactly one Right+B frame restore correct6-3 at44322;
the longer Right holds do not. The latest successful pair is43045/43046,
retained as [repaired fractional lead](candidates/repaired-fraction-lead.fm2),
SHA256 `ae099daadc65b4b79e3e1177672d10a7746e92f8e551b337b68c939d833f7d46`.
It retains the earlier1/8-pixel lead until the narrow edge, then sacrifices it
to recover the original jump schedule. This is an actual completed section
continuation in native screening, not a claim based on an unchanged suffix
that fails. It ties the published next-level time; no new section gain is found.
[Repair checkpoints](evidence/repair-checkpoints.csv) compare the reference,
unrepaired lead and successful repair through the actual next-level event.

| Family | Explicit entries | Main bounded result |
| --- | ---: | --- |
| Contact masks | 193 | 25 entries preserve6-3 at44322; none earlier |
| Height and release | 205 | 127 retain target placement; high contact uses ordinary cloud route |
| Earlier attachment | 769 | No earlier tested X1470/X1500/X1550 crossing |
| Four falling inputs, two parts | 1298 | 54 variants retain1/8 pixel; no earlier floor landing |
| Leading continuations | 4 | All three changed routes miss the narrow floor edge |
| Landing/jump repair | 46 | Edge repaired; later unshifted route stalls |
| Suffix alignment, three parents | 30 | No6-3 by44400 |
| Fractional braking repair | 40 | 14 valid repaired6-3 ties at44322 |
| Total | **2585** | **2555 distinct full input-movie hashes** |

All11 native batches restore full savestates and pass their baseline/restoration
and explicit noop terminal-RAM checks; alignment zero-shift movies are byte-identical to their
parents. Automatic direct/restored controls are additional to the explicit
entry count. Read-only terrain evidence confirms both pipes are loaded solid
geometry. The known vine placement really moves past them and permits live
continuation; the ordinary-side control is blocked before the taller pipe.
No direct ending placement, earlier6-3 arrival, or R000 improvement was found
in these finite families. Other approach histories and route combinations are
not ruled out. R000 does not visit6-2, and this research parent's long prefix
must not be treated as a competitive R000 route. Root separately evaluates
route relevance and performs original-start FCEUX validation.


## Destination-byte interpretation correction

The earlier description "cloud area35" confused the destination byte with the
active area. The high-contact trace retains destination180 ($b4) through the
area initialization, then the parser changes it to35 ($23), entrance10, at42922
before control becomes ready at43238. `GetAreaDataAddrs` consumes AreaPointer
when initializing an area (`prg.asm`:3974 onward), while `ParseRow0e` can replace
AreaPointer/EntrancePage with a future exit (`prg.asm`:6996–7014). The cloud
stream used by3-1/6-2 contains world-specific return commands
(`levels/enemies.asm`:191–195). Thus35 is the later return destination, not an
active-cloud identifier. The conclusion is an ordinary cloud transition; raw
trace bytes and original manifests are preserved unchanged. The cumulative
summary's `destination` fields are raw future-pointer observations throughout.
