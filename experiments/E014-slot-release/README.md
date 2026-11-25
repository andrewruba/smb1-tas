# E014 — Free the earlier lower-cannon slot

**No earlier usable lower Bill in these bounds.** We tested8,767 explicit trial
entries (7,619 distinct movies). Keeping the earlier Goomba alive redirects the
paratroopa into slot3, but the Goomba itself clears slot1 one frame too late and
the cannon cooldown is behind. Other inputs free slot1 in time only while Mario
is too far left. Three selected full-start FCEUX replays confirm these effects;
none reaches correct8-3 readiness by13250 (R000:13122). No run saving is claimed.

## Hypothesis and controls

The [plan was committed before trials](https://github.com/andrewruba/smb1-tas/commit/58e51397a2fe3fb1e5d9402bee0d3abb5c482188).
Parent R000; follow-up to [E013](../E013-bill-direction/README.md). On the baseline
RNG schedule, slot1 selects lower cannon3 at12223, one frame before slot0's
successful12224 allocation. Slot1 instead contains the final green paratroopa,
loaded12208. Try freeing/reassigning it while retaining a zero cannon timer and
Mario's right-safe position when the Bill chooses direction. The cap was10,000
entries; short screens stop12280, selected continuations13250.

Only controller inputs change. Shared harness, timing tools, ROM and emulators
remain unchanged. The experiment-local observer follows all six enemy slots,
cannon3 cooldown, parser state and final-cannon Bill allocations/accepted flight.
Unrestricted controller masks are permitted. The14 native runs pass baseline
restoration and no-op movie/RAM checks, and all14 observer runs pass repeated
baseline RAM/event/checkpoint checks. Observers and FCEUX are verification passes,
not additional trial variants.

Frame numbers use the existing one-based FM2/after-frame convention. Cannon3 is
the final lower cannon atX3056; its Bill initializes atY184. Actual accepted
rightward flight near this cannon requires integer Mario X≥3097, plus the other
acceptance conditions. Earlier allocation, an empty slot or zero cooldown after
a frame is insufficient on its own. Score the correct8-3 control-ready predicate,
not flag contact or projectile timing.

## What worked, and why it did not pay off

| Selected movie | Slot/shot result confirmed in FCEUX | Continuation through13250 |
| --- | --- | --- |
| [redirect-paratroopa.fm2](candidates/redirect-paratroopa.fm2) | Paratroopa loads in slot3 at12208; Goomba remains in slot1 at12223 and clears12224. Cannon3 timer2 at12223. Lower shot initializes12232 and flies right12233,8 frames late. | Pit fall12340, LoseLife12596; no8-3 |
| [free-slot-stalled.fm2](candidates/free-slot-stalled.fm2) | Slot1 empty by12223, but timer decrements1→0 on that frame; Mario X3042.9375 at both12223/12224. No accepted lower Bill. | Death animation12443, LoseLife12650; no8-3 |
| [delayed-paratroopa.fm2](candidates/delayed-paratroopa.fm2) | Paratroopa loads three frames later,12211, but still takes slot1. Lower allocation12224 is rejected12225 while Mario is X3075.25. | No observed death through13250; still no8-3 |

The redirected movie holds A12145 for8 rather than4 frames and RB12161–12166,
retaining the original A bits in that steering interval. It avoids the Goomba
stomp without losing baseline Mario X at12223. Nevertheless, the camera is2986
and the Goomba is2914, so slot1 remains occupied. Its upper Bill still fires22
frames earlier, as in E013; that is not an earlier lower shot.

The empty-slot movie shortens A12168 to6 frames and presses Left12210–12211,
retaining other A/vertical bits. It leaves Mario **54.0625 pixels short** of the
minimum rightward-acceptance position (56 pixels behind baseline at12223).
The third movie changes only12203 from RB to R; the resulting camera/load delay
also delays slot0 clearance, so the paratroopa is not reassigned.

Across all short screens, accepted lower-right flight never precedes12225.
The greatest Mario X with slot1 empty at12223 in the active normal-engine area
is3042.9375. Near-route Goomba-avoidance setups retain slot1's Goomba and cannon3
cooldown≥2. These screens do not evaluate8-3; only the selected continuation batch
and three FCEUX replays support the downstream negative result.

## Code constraints learned

See [source notes](earlier/CODE_NOTES.md) for exact lines in the byte-verified
pinned disassembly and the source-backed distinction between facts and hypotheses.

- Ordinary enemy parsing visits slots0→5 before cannons. Keeping Goomba1 alive
  makes the final paratroopa choose slot3 because slots0 and2 are also occupied.
  Cannon processing later visits slots2,1,0. The new paratroopa is far ahead of
  Mario at12223, so directly stomping it then is unavailable on this approach.
- The living Goomba's offscreen removal uses a strict boundary. At camera2986,
  Goomba X2914 has not crossed it. This route removes it12224. Advancing removal
  also needs the cannon cooldown fixed; changing only slot occupancy is insufficient.
- Delaying the original stomp by a few frames does not smoothly delay removal:
  its disappearance timer ticks on21-frame intervals. To clear it12220 with the
  measured timer phase requires a stomp on12178 or later,19 frames after baseline.
- A temporary lower Bill allocated12207 could occupy slot1 while the paratroopa
  is parsed12208, then be rejected and free the slot. But that attempt resets
  cannon3 cooldown to14. Only four selections of cannon3 occur across all three
  slots through12223 on the measured RNG schedule, so that particular attempt
  cannot also produce another lower shot12223. This is code/trace reasoning,
  not a successful input-only demonstration.

The next materially different setup would need to change earlier Goomba
position/clearance **and** cooldown, or create camera/parser separation without
losing Mario's required X. These finite grids do not rule that out. Repeating
single late jump/pulse variants without changing either constraint is unlikely
to add evidence.

## Exact finite search bounds

| Family / run folders | Entries | Branch / horizon | Bounds |
| --- | ---: | --- | --- |
| Contact `contact-001/002` |1325|12120 /12280|First A start12133–12154,hold0–24; second start12160–12180 step2,hold0–24 step2; joint first starts12142/45/48 and holds0/6/9/12/16/20/26 × second starts12160–12180 step4,holds0/3/7/13/20; one no-op per part |
| Steering `steering-001…004` |3204|12120 /12280|First A holds8/9/10/12 × pulse starts12140–12212 step3 × lengths1/2/3/6 × R,RB,L,LB,LR,LRB,B,neutral; preserve A/vertical; one no-op per part |
| Earlier `earlier-*` |1800|11750 /12280|E013 upper-earlier seed; seven earlier hops and early steering, with upper-seed and R000 controls; exact bounds in [earlier report](earlier/README.md) |
| Parser `parser-001/002` |1532|12120 /12280|Second A holds6/7/8 × pulse starts12200–12216 × lengths1/2/3 × the eight masks above plus Down and Down+Left+Right; first hop remains baseline; one no-op per part |
| Joint earlier `joint-001/002` |902|12030 /12280|A12039 shift−2/0/+2,hold0/1/2/4/8/16 × A12102 shift−2…+2,hold8/11/13/16/20 × A12145 hold4/9; one no-op per part |
| Selected continuation |4|12120 /13250|Three retained movies plus R000 no-op; full correct8-3 target |

Counts include duplicate/no-op movies and repeated horizons. An initial unsplit
contact config was rejected by the existing1000-entry limit before emulation;
it is excluded. Families were split to respect that limit without changing the
harness. All completed screens except the earlier family use R000 as their seed.

## Evidence, interpretation and reproduction

[results.csv](results.csv) retains selected results, with run savings unmeasured.
[evidence/run-summary.json](evidence/run-summary.json) pins all run/observer
manifests, input counts and toolchain hashes. [screening.csv](evidence/screening.csv)
has one compact row per explicit entry including movie hash, slot/cooldown state
and Bill timing. [validation.json](evidence/validation.json) and
[fceux-checkpoints.csv](evidence/fceux-checkpoints.csv) preserve independent FCEUX
measurements. [sources.json](evidence/sources.json) pins scripts and selected FM2s.
The reference FCEUX trace is the existing unchanged E013 R000 replay; its baseline
checkpoints and Bill events match the new native controls. The three selected
FCEUX movies match all42 shared native checkpoints, shot events and failure fields.

`slot1_free_after12223` is after the entire frame. A successful new Bill could
occupy a slot that was free earlier that frame. Before-input fields are also not
an observation at the exact cannon-processing instruction. In particular, the
free-slot movie's after-frame timer0 results from a decrement during12223; it was
not already0 for that selection. A blank death field is not survival evidence;
check pit height and LoseLife too. We explicitly distinguish the third movie's
missing target from the observed deaths in the first two.

Run from repository root using fresh output names; full trial movies, traces,
savestates and screenshots stay ignored under `local/experiments/E014/`:

```sh
python3 experiments/E014-slot-release/generate.py --family contact --part 0 --out local/experiments/E014/repro-contact.json
python3 scripts/try_inputs.py --config local/experiments/E014/repro-contact.json --out local/experiments/E014/repro-contact --timeout 180
python3 experiments/E014-slot-release/observe.py --run local/experiments/E014/repro-contact --out local/experiments/E014/repro-contact-observed
python3 experiments/E014-slot-release/joint_earlier.py --part 0 --out local/experiments/E014/repro-joint.json
python3 scripts/try_inputs.py --config experiments/E014-slot-release/selected-continuation.json --out local/experiments/E014/repro-selected --timeout 180
python3 experiments/E013-bill-direction/inspect_fceux.py --movie experiments/E014-slot-release/candidates/free-slot-stalled.fm2 --out local/experiments/E014/repro-fceux-free
```

`generate.py` supports contact parts0/1, steering0…3 and parser0/1;
`joint_earlier.py` supports0/1. Earlier-family commands are in its report.
Repeat FCEUX for each retained movie. `summarize.py` regenerates the aggregate
from the original named local folders and asserts counts, hashes, slot-position
bounds, shot timing and selected next-level failures. No record was promoted.
