# E042 — Bounded interior exit search

This definition starts from the measured inside-pipe landing and asks whether mixed controller inputs can recover useful speed while preserving enough camera separation for the later wrong warp. It has **not run**. The four-entry direct-pipe pilot established the mechanism; its slower inherited continuation is not a time saving.

The first launch from definition commit `b564fba` stopped while constructing the Lua job, before invoking the emulator. The shared fixed-input serializer does not accept floating-point ranking data. The failed attempt remains at `local/experiments/E042/interior-search-001/search.json`; no adaptive input was emulated. A local serializer now accepts finite fractional numbers while preserving the shared scalar encoding, and `--check` serializes the entire actual job shape. Inputs, ranking, scope and bounds are unchanged. A new execution still requires root review, commit and GO; the failed directory will not be reused.

The complete parent is `../direct-pipe/candidates/contact-a.fm2`, SHA256 `687e85ae95d3e85c9d6a5f33736d22f42c863888e46ee4bcdfda114c22809471`. Replay its original start through7065 before saving a complete native state. Actual7065 RAM gives X1151.25, camera1034, separation117.25, Y144/grounded, current/cached speed0, force252, facing/moving2, collision253 and side timer16. The pinned source trace and compact branch/control evidence reconstruct this state. Contact-b has a different full history and is not transplanted into this branch.

The verified disassembly, workflow, scoring, acceleration, WR setup, toolchain, E006 hypotheses and bounded-harness guidance were consulted. A custom worker adapted from E039 is needed because `try_inputs.py` accepts fixed histories; this experiment chooses one-frame children adaptively and retains complete emulator savestates. Shared tools and emulator code are unchanged.

## Fixed scope

Search **7066–7141**, exactly76 editable frames, once. Try all64 combinations of R/L/U/Down/B/A using native/FM2 bits128/64/16/32/2/1. Both opposing direction pairs remain intact. Start, Select, controller2, commands, headers and every row outside the prefix stay inherited. Width256 includes the protected parent. The hard ceiling is **1,245,184 one-frame expansions**. Process timeout900seconds bounds the attempt; a timeout is a preserved failure, not permission to rerun or expand it.

There are no automatic suffix trials, no alternate ranking pass and no second parent. At7141, retain every surviving frontier history locally and automatically export at most32 as complete original-start FM2s. Their inherited suffixes are **unplayed** by this search. A promising prefix requires a separately defined continuation and calibrated original-start FCEUX validation before any runtime claim.

## Actual geometry and mechanism

At the branch, loaded RAM contains pipe tops12/13 at X1152/1168,Y160, bodies14/15 atY176/192, blocks52/5d at X1216/1232,Y144, a taller pipe at X1248/1264,Y96, and blocks52/5c at X1280/1296,Y144. FloorY208 and the later destination pipe topY160 are also loaded. `evidence/geometry.csv` records actual bytes/addresses, checked against the existing branch snapshot.

Small Mario's feet are X+3/+12,Y+32. The first pipe's lower Y144 foothold supports pre-collision integerX through1180; an ejection can leave final X1181 still grounded. The left blocks support Y112 over X1204–1244, the tall pipe supports Y64 over X1236–1276, and the right blocks support Y112 over X1268–1308. These geometric support intervals do not guarantee unobstructed access. Side and enemy collision can still prevent a route.

The measured B-only witness adds1px and refreshes side timer16 every frame7066–7085. It reaches integer separation132 on7080 and137 on7085. Its7086 jump survives the plant but reaches7110 slowly, then fails the inherited continuation. Mixed inputs may trade some of that offset for acceleration or a higher jump. Source branches are ground facing/skid/friction at `prg.asm:4735–4802,4991–5127`, foot/side collision at11180–11332/11547–11587 and camera suppression at4165. A plant hit is handled by the actual emulator; the worker does not substitute a hitbox approximation. The already-raised plant starts descending7078, with Y140 on7085, confirmed in existing native evidence. See source collision order at10468–10518 and movement at9717–9774.

## Retention and honest limits

The16 phases combine four regions (X<1182;1182≤X<1236;1236≤X<1278;X≥1278) with grounded cached speed<25, grounded cached speed≥25, airborne rising, or airborne nonrising. The regional Y preferences are144/112/64/112, reflecting the interior, left blocks, tall pipe and right blocks. They are **soft ranking preferences**, not eligibility limits or exact support boundaries; lower routes and different heights remain eligible.

Let `S=floor(X)−camera`. Global score is `P=X+3·signedSpeed/16−2·max(132−S,0)−0.5·max(Y−regionalY,0)`. Global ties prefer higher cached speed, then lexicographic complete masks. Offset order prefers `min(S,150)`, then global order. The four per-phase progress slots use a separate acceleration score `A=X+20·signedSpeed/16−0.5·max(Y−regionalY,0)`, with **no separation penalty**; ties prefer cached speed, then masks. This longer velocity horizon protects slow initial acceleration before cached speed11, while the offset slots preserve repeated neutral corrections. Insert the exact protected parent first, counting toward the first four slots of its phase. Fill each phase to four by acceleration order, then eight by offset order; fill unused width globally by the original P score. Final ordering also retains the original P score. No separation threshold is used to prune eligibility, and neither velocity projection is a timing bound.

Eligibility requires world3/level1, mode1/task3, engine8, underground type2, Y-high1. It does not impose destination, X, Y-low, speed-sign or motion restrictions. Engine3 and room transitions are outside the active search domain. Every generated unique engine3 state in the same underground room is nevertheless archived as `source_pipe_entry`, regardless of destination, before exclusion; it receives no automatic continuation. Every unique generated active state can emit an entry-transition archive event for first-pipe exit with S≥132, left-block support, tall-pipe support, right-block support, or X ahead of same-frame E017 with S≥132. These predicates compare only with the immediate parent and can recur after becoming false; they are not once-ever lineage events. Exact masks are archived before pruning. These events do not prove comparable speed/geometry or time saving. All archived events and final frontier states remain recoverable with `export_prefix.py`; no gameplay occurs during export.

Each branch restores a **complete emulator savestate**. Layer deduplication uses only the2048-byte RAM snapshot, explicitly a heuristic rather than complete machine equivalence. There is no additional partial physics bucket merge, which could erase relevant plant/terrain state. Width, ranking, eligibility and finite horizon can still prune useful paths. A negative result closes only this declared search.

At7141 the comparable E017 state is X1303.875, camera1171, separation132.875, Y84 and raw40. Final ordering first prefers X≥1305.5/raw40/S≥132 with destination47/0, then X ahead of E017/S≥132, then progress. The stronger position threshold comes from the optimistic2.5px/frame budget to an earlier pipe boundary; it is not observed pipe entry or a frame-rule saving. Actual success ultimately means an earlier correct8-1 arrival and verified complete finish.

## Restoration, provenance and execution

The driver pins the full parent, runner, ROM, toolchain, imports, source code, existing traces and all definition files. It checks exact parent7065 RAM,45 prior full snapshots through7110, and3,876 watched values through7141. The protected original parent is replayed directly and then repeated after all branching, comparing every frame's RAM/counter (76frames each). Every child checks its restored counter and its advanced counter against the corresponding baseline frame; the first child of each parent checks all RAM. Both controller ports are assigned before every advance. No RAM/ROM/register writes are introduced.

The worker archives every retained final's RAM/masks and all useful event prefixes. There is no claim that a union of layer peaks is one feasible trajectory. A selected result must be replayed as its exact complete movie before using it as another branch parent.

```sh
python3 experiments/E042-top-clip-force-phase/interior-search/search.py --check
# Only after root review, commit and GO:
python3 experiments/E042-top-clip-force-phase/interior-search/search.py --out local/experiments/E042/interior-search-002
# Recover an archived prefix without gameplay:
python3 experiments/E042-top-clip-force-phase/interior-search/export_prefix.py --run local/experiments/E042/interior-search-002 --source events --id 1 --out local/experiments/E042/recovered-event-1.fm2
```

Root owns Git, global metadata and FCEUX. This arm owns only `interior-search/`.
