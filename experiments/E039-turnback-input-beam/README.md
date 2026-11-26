# E039 — Joint approach, destination loading and return to water

## Completed result: no earlier water arrival in this bounded search

Definition commit `0488972` ran **893,984 adaptive expansions** over all 111
layers. It generated **848 distinct pipe-entry states**, all with destination
2/0. The earliest entry remains **16549**. The defined reservoir selected 64
entries: 11 frame/destination group representatives and 53 additional entries.
Their fixed continuations consumed 15,968 frames and all reached correct water
readiness by 16800. The best remains **16719**, tying R000; no repair or record
promotion followed.

| Selected water readiness | Entries | Difference from R000 |
| --- | ---: | --- |
| 16719 | 16 | Tie |
| 16720 | 39 | 1 frame later |
| 16721–16730 | 9 | 2–11 frames later |

All 16 generated earliest-entry states were included and tied. Their full 2 KiB
RAM at 16800 equals the R000 control; this is RAM evidence, not proof of complete
emulator-state identity. The other 48 selected continuations are later and have
different terminal RAM. The 784 excluded entry states remain recoverable but
were not individually continued. Earlier entry alone was never the score.

All three direct anchor controls and their three repeated continuations passed
per-frame full-RAM/counter checks. They reproduce water at 16719 for R000,
16728 for E009 and 16740 for E018. The E018 full-anchor control includes its
later original changes through 16600; a beam prefix truncated at 16560 resumes
R000 afterward and is not validated by that full-anchor outcome.

## Useful intermediate observations retained

Actual destination 2/0 first appears among the generated states on **16507**,
eight frames before R000 and three before the retained E009 route. Those states
are still moving right at speed 27 at X3457/camera3345. Both grounded Y128 and
newly jumping Y123 versions occur. The retained best-scored example is
`candidates/early-destination.fm2`, ending its changed prefix at the Y123 state.
Its later inherited continuation was not separately run.

Among archived useful rows, the first loaded leftward states occur on **16512**,
the same frame as E009. The changed prefix retained as
`candidates/loaded-left-setup.fm2` reaches grounded X3456.9375/Y128, speed −2,
force96: 0.875px farther left than E009's measured X3457.8125. It changes 14
controller rows, from 16489 through 16511. The recorded 16532 X3443.25/speed−26
state belongs to R000 itself; useful-state labels can include the baseline, and
that unchanged movie is not retained as a changed witness. The two retained
prefixes are distinct histories, not a trajectory joining their best observations.
The first recorded loaded pipe-top support
still occurs on 16547, matching R000. The defined search did not convert these
earlier or farther-left intermediate states into earlier checked water readiness.

The two retained movies are exact input-prefix witnesses followed by R000's
suffix. Their full-run finish is unmeasured. Recovering the second movie from
the archived prefix added no emulator trial. `retained-candidates.json` records
their source, hashes and changed-row counts. The catalog rejects a retained
changed witness with the parent hash and labels recorded examples that reproduce
an anchor prefix. No unsupported claim of a completed changed run is made.

## Evidence and verification limits

This result is **native-only**. No new FCEUX replay or calibrated finish check
was performed for E039. The native controls verify restoration and deterministic
replay, not cross-emulator timing. There is no demonstrated full-run saving.

`catalog.py` checks the 17 definition pins against the clean source commit and
current executable/data files, reconstructs the complete job and all 206 exported
movies, checks every entry's fields against its recorded RAM, independently
recomputes the reservoir selection, and verifies counts and continuation outcomes.
It also checks the two retained witnesses. Compact evidence includes:

- `evidence/summary.json`, `source-run.json` and `definition-verification.json`.
- `evidence/entry-selection.csv`: all 64 measured transition outcomes.
- `evidence/layer-screening.csv`: every layer and useful-state counts.
- `evidence/useful-examples.json`: exact masks for selected intermediate states.
- `evidence/controls.csv`: the three direct anchor outcomes; completion of the
  pinned worker evidences their unchanged repeat checks.

All 48,664 useful rows, 848 entries, excluded prefixes and bulk logs remain under
ignored `local/experiments/E039/joint-001/`. The catalog does not replay them.
These finite beam, bucket, phase and reservoir limits do not prove that every
possible controller route is optimal. This definition is closed without a wider
search or another repair family.

```sh
python3 experiments/E039-turnback-input-beam/catalog.py --write
python3 experiments/E039-turnback-input-beam/catalog.py
```

## Definition before execution

Parent R000, original-start movie SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
At definition time no emulator search or new gameplay trial had run. Root
reviewed and committed the definition before GO; any E038 gain had priority.
Root owns git, generated progress, independent FCEUX and record promotion.

The required workflow, timing, toolchain, verified game code, acceleration and
E006 hypothesis references were read, followed by E002/E005/E009/E017/E018
outcomes. This experiment uses controller inputs and full emulator savestates.
It changes no RAM, CPU registers, ROM, emulator or shared tool. It concerns the
ordinary third-room turn-back route; no parked investigation is resumed.

## Concrete gap and existing evidence

E002's 842 entries rebuild braking/LR/turn-hop inputs beginning at 16483 while
keeping the approach hop at 16462 and its A duration. E005's 886 entries vary
only Down on the inherited return. E009's 2,922 entries vary grounded braking,
turn-hop removal and return timings, retaining the same early approach hop.
Its best changed water arrival is 16728, nine frames after R000. E017's next-test
proposal led to E018's 174-entry two-hop arm, which starts from E009's already
chosen grounded state at 16512; the only successful changed water route reaches
16740. These results do not cover a joint change to the earlier approach hop,
its landing/facing state, the destination-loading turn, and return-pipe height.

There is a concrete reason to join those choices. The approach crosses the same
pipe later used for the return. Changing its early A timing/hold can change
where and when Mario lands near the braking point. R000 lands at 16501,
loads destination 2/0 at 16515 and starts moving left at 16517. E009's grounded
route loads that destination at 16510 and moves left at 16512, but returns with
insufficient speed/height. E018 shows that a faster intermediate hop can instead
meet the pipe's side too low. Earlier loading, leftward progress and cached speed
must therefore be judged together with actual return contact.

`prior-evidence.json` extracts and hashes existing original-start FCEUX evidence
from `local/experiments/E025/fresh-r000-001/`. At **16449**, the first floor
landing, Mario is X3323.25/Y128, speed 40, force 36, facing right, camera 3211.
The next input is editable; the original Left preparation and first A are
16461/16462. This earlier branch includes the untested approach setup.

Existing visit-16 columns 212/213 contain `$10/$11` pipe tops at X3392/3408,
Y112. Foot probes X+3/X+12 give integer Mario X3396–3404; support is player Y80.
R000 reaches the top at 16547, is X3407.375 on 16548, and enters on Down at
16549 with X3404.875. Grounded Down filtering can change that input frame's
movement; no unpressed-Down position is treated as actual entry evidence.

Verified `prg.asm` source anchors: input filtering and jump dispatch 4357–4398,
4910–5048; ground/air facing 4735–4802; low-speed skid 5055–5085; destination
assignment `ParseRow0e` 6997–7013; foot landing/pipe handling 11180–11235 and
11497–11513. Destination 2/0 is an actual state condition. Camera 3345 is the
observed R000/E009 loading point and a ranking heuristic, not a hard eligibility
condition or a claim that another parser state cannot load sooner.

## Exact bounds and protected histories

`plan.json` fixes branch **16449**, adaptive inputs **16450–16560** inclusive,
and transition observation through **16800**. Try all 32 R/L/Down/B/A masks at
each retained state, using native/FM2 bits 128/64/32/2/1. L+R is preserved;
no Up/Start/Select is added. Controller 2 and reset history remain unchanged.

Width **256** includes all protected histories. The adaptive ceiling is
**111 × 256 × 32 = 909,312** one-frame expansions. No wider pass, alternative
ranking or repair grid is implicit. Up to **64** selected pipe-entry states get
fixed original-suffix continuations, at most **22,400** additional frame advances.
Conditional input trials: zero.

Protect these measured anchors only while their current prefix is active:

- R000: water ready 16719.
- E009 `fastest-grounded-water.fm2`: water ready 16728.
- E018 turn `late-water.fm2`: water ready 16740.

All hashes are pinned. Both changed movies first differ from R000 at 16491,
so they share the complete original input prefix through branch 16449. The
driver checks that identity, commands/controller 2 and the allowed masks.
Each anchor receives a direct continuation through 16800 and one unchanged
repeat, checking every frame's full 2 KiB RAM and emulator counter. These six
controls are separate from adaptive counts. After engine 3 first appears, an
anchor may never re-enter the active beam. Common input prefixes are protected
once, and protected paths count toward width and phase quotas.

Every child restores a complete emulator savestate. First restore of each
parent checks all RAM; every child checks the counter and sets both controllers.
Identical RAM is merged within a layer only as an explicit pruning heuristic,
not proof of complete emulator equivalence. Exact physics buckets retain
position/fractions, vertical motion/forces, facing/direction, cached/current
speed, friction/caps, running state, input history, collision, camera, destination,
and selected parser fields. Protected anchors may share a bucket; all other
selected nodes use at most one per bucket.

## Goal-aware ranking and phases

Let `dpipe(X)` be distance to `[3396, 3405−1/256]`. Define `loaded` using current
AreaPointer 2 and EntrancePage 0 while still in the castle. Ranking is:

- Loaded: `1000 − dpipe(X) − 0.5·dpipe(X+3·vx/16) − 0.5·abs(Y−80)`.
- Unloaded: `−max(3345−camera,0) − 0.5·max(stopX−3458,0)
  − 0.25·abs(Y−approachY)`, where `stopX=X+max(vx,0)^2/57`, and
  `approachY=80` before X3424, otherwise 128.

Here `vx` is signed raw horizontal speed. The stopping estimate uses continuous
deceleration at 456/256 raw units/frame purely to penalize overshooting the
turning region. Ground skid and fractional updates make it an approximation;
neither score is a lower bound, proof of feasibility or measured time saving.
The height preference rewards crossing the pipe and then landing for the turn.
The loaded bonus prioritizes an actual destination update, not camera motion
alone. Ties prefer loaded state, smaller relevant distance, higher cached speed,
then lexicographic raw masks.

Insert protected anchors first, reserve up to **24** nodes per phase, then fill
remaining width by global ranking. Already-protected nodes count toward quotas.
There are eight phases:

| Phase | Predicate |
| --- | --- |
| 1 | Unloaded, grounded, cached speed >=25 |
| 2 | Unloaded, grounded, cached speed <25 |
| 3 | Unloaded, airborne and rising |
| 4 | Unloaded, airborne and nonrising |
| 5 | Loaded, X>=3424, grounded |
| 6 | Loaded, X>=3424, airborne and rising |
| 7 | Loaded, X>=3424, airborne and nonrising |
| 8 | Loaded, X<3424, any active movement state |

The quota sum is 192, leaving capacity for global choices within width 256.
Phases preserve approach, landing/braking, return arc and near-pipe contact
classes. Selection remains heuristic and may prune useful histories. Active
eligibility is world7/level3/mode1/task3/engine8/castle type3/Y-high1. Correct
water readiness is terminal, and engine-3 castle entries are archived regardless
of destination metadata. Neither camera 3345 nor loaded destination is required
for active exploration.

## Entry selection, readiness and retained evidence

Archive every unique generated pipe entry, including exact mask prefix and RAM.
Maintain the best 64 group representatives for `(entry frame,pointer,entrance)`
and best 64 entries overall. Prefer expected destination 2/0, then earlier entry,
smaller absolute X-to-camera offset, then lexicographic masks. Select group
representatives first; fill unused slots with other entries under the same order.
Excluded entries remain recoverable through `export_entry.py` without rerunning
the search. This bounded reservoir is not exhaustive over later transition states.

For each selected entry, restore its full state and run the unchanged R000 suffix
through 16800. Check every frame for the calibrated water predicate: world7,
level3, mode1/task3, engine8, water area0, pointer2/entrance0. The castle destination
bytes alone do not satisfy that predicate. The earliest possible entry is 16450,
so the maximum is `64 × (16800−16450) = 22,400` continuation frame advances.

Primary success is **correct water control readiness before 16719**, not early
camera loading, reversal, pipe contact or a favorable heuristic score. Any actual
earlier arrival earns a separately defined downstream input alignment/repair
and original-start FCEUX check, ultimately requiring the calibrated displayed
finish before17868 for record promotion. E038 gains take priority and may change
the appropriate parent; this definition does not automatically compose them.

Archive early destination updates, loaded grounded returns, pipe clearance,
alignment and leftward position leads even when pruned. Export the best-scored
prefix per layer, best 32 final active histories and every selected entry prefix
as full original-start FM2s with inherited suffix. Export adds no gameplay trial.
Only selected movies and compact results enter git; bulk logs remain ignored.

## Reproduction

```sh
python3 experiments/E039-turnback-input-beam/search.py --check
# After root reviews, commits and gives GO only:
python3 experiments/E039-turnback-input-beam/search.py --out local/experiments/E039/joint-001
```

The driver pins inputs, source/evidence, worker, imports, runner and toolchain
before execution. It preserves execution/output hashes and failed status.
No existing bounded negative is reinterpreted as a global impossibility claim.
