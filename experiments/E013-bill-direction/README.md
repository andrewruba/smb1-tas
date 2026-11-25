# E013 — Bullet Bill timing and direction

**The shots are manipulable, but these attempts did not improve 8-2 completion.**
Across 3,575 explicit trial entries (3,414 distinct movie hashes), we found an
upper Bill firing 22 frames earlier and a lower Bill half a pixel ahead without
an earlier spawn. We also turned the early-left E010 setup into a later rightward
shot. Pinned FCEUX replay from the movie start confirms all three effects. Every
changed continuation tested through frame 13250 misses correct 8-3 readiness;
R000 reaches it at 13122. No record is promoted and no full-run saving is claimed.

## Hypothesis and scoring

The [committed plan](https://github.com/andrewruba/smb1-tas/commit/dd34d4bcbe2a3ab786691da208fc008bc65413de)
extends [E010](../E010-cannon-history/README.md). Its early lower Bill initialized
at 12199, 25 frames before R000, but went left while Mario stalled and then died.
Vary later jump/steering setup and rebuild that seed's approach to obtain an
earlier **usable** shot. The cap was 12,000 explicit input trials; we stopped at
3,575 after screening and finite continuation grids.

All frame numbers are one-based FM2 input frames, observed after execution. The
final cannons are at world X3056. Their cannon Y coordinates are 160 and 192;
the initialized enemy Y values are **152 (upper)** and **184 (lower)**. Keep
those heights separate: an earlier upper shot is not an earlier lower shot.
Initialization is enemy ID51/state0; accepted flight requires observed state1
and direction1 (right) or2 (left), normally on the following frame.

The level objective is the same correct-route 8-3 predicate used by the existing
harness: world/level indices 7/2, operating mode/task 1/3, engine8, area type1,
area pointer33, entrance page8. Spawn timing and trajectory are diagnostics,
not saved level or run time. Shared harness, timing tools, ROM and emulators were
unchanged. All mutations are controller inputs, including unrestricted masks;
observers only read game state.

## Confirmed effects

| Selected movie | Lower initialization → flight | Upper initialization → flight | Effect relative to R000 |
| --- | --- | --- | --- |
| R000 | 12224 → 12225, right | 12250 → 12251, right | Reference |
| [upper-earlier.fm2](candidates/upper-earlier.fm2) | 12232 → 12233, right | **12228 → 12229, right** | Upper 22 frames earlier; lower 8 later |
| [lower-phase-lead.fm2](candidates/lower-phase-lead.fm2) | 12224 → 12225, right | 12253 → 12254, right | Lower trajectory **0.5 pixels ahead**, same spawn |
| [early-left-survives.fm2](candidates/early-left-survives.fm2) | 12199 → 12200, left | First accepted upper 12406 → 12407, left | Retains E010's early shot and survives its immediate failure, but dies later |
| [early-seed-right.fm2](candidates/early-seed-right.fm2) | 12231 → 12232, right | 12237 → 12238, right | Direction flips relative to E010 seed; lower shot 32 frames later than seed, 7 later than R000 |

- **Earlier upper shot:** extend the A hold beginning12145 from4 to9 frames,
  preserving steering. At frame12251, its upper Bill is33 pixels ahead of R000's
  corresponding upper Bill (22 × 1.5 pixels/frame). This also changes the lower
  shot and Mario's subsequent paratroopa contact.
- **Lower half-pixel lead:** replace horizontal/B input at12168 with Left for
  one frame, retaining A. Ten related L/LB perturbations produce the same effect.
  The reused enemy slot carries horizontal fraction128 instead of0 into cannon
  initialization. The first rightward movement is X3058 instead of3057.5; speed
  remains1.5 pixels/frame. FCEUX shows exactly0.5 pixels difference on every frame
  12225–12470, through the baseline bounce frame. Mario is behind, so this lead
  alone does not establish a useful route.
- **Direction control from the early seed:** shorten its A hold starting12103
  from20 to13 frames and steer RB continuously12110–12247, preserving other A
  input. Mario gets to the right of the cannon; the accepted lower Bill travels
  right. The earlier leftward shot is lost. The separate rescued-left movie
  keeps the12199 shot but eventually enters the death animation at12485.

These are full movies with experimental continuations, not successful runs.
The name `early-left-survives` refers only to surviving the original immediate
failure, not survival to the next level.

## What the game code explains

Source: the byte-verified disassembly at
`1cc3c92cbbe8cda44903657f3da332688e806a89`, documented in
[GAME_CODE.md](../../docs/GAME_CODE.md).

1. `ProcessCannons` (`prg.asm:5665`) visits enemy slots2,1,0. An occupied slot
   skips both the cannon cooldown decrement and new allocation. A free slot
   selects a cannon using its RNG byte; in this baseline secondary hard mode
   uses mask7, and only indices0–5 are valid. A nonzero timer decrements; zero
   permits allocation if the master timer is clear. Allocation resets it to14.
   Cannon records are reused without clearing their old timers.
2. `BulletBillHandler` (`prg.asm:5737`) chooses direction from **Mario's position
   relative to the cannon**, not Mario's facing or the pressed direction. Its
   proximity test inherits carry from `PlayerEnemyDiff` (`prg.asm:11893`). Near
   X3056, accepted rightward motion requires integer Mario X **at least3097**;
   accepted leftward motion requires X **at most3017**, subject to offscreen
   checks. A state0 allocation near Mario can be erased before accepted flight.
3. `FireCannon` and `EraseEnemyObject` do not clear `Enemy_X_MoveForce`
   (`$0401+slot`). The former occupant's fractional position can therefore
   survive reuse and advance a shot by half a pixel. This is a fractional phase
   difference, not faster projectile movement.

The baseline trace makes the next narrow target concrete. Mario first reaches
right-safe X at frame12223 (X3098.9375), so initialization12222 could in principle
choose right on12223. But no slot samples lower cannon3 at12222. On12223 only
slot1 selects cannon3, and a green paratroopa (ID14, loaded12208) occupies it.
Slot0 selects cannon3 at12224 and produces the baseline shot. Cannon3's timer
has already reached0 at12215.

**An unachieved setup target is keeping slot1 free at12223 while retaining the
right-safe approach and a zero cannon3 timer.** Earlier enemy assignment, spawn
suppression or a different contact route may do that. These finite grids did
not. The RNG/slot argument describes the measured baseline schedule, not a proof
that12224 is an absolute lower bound for every possible route.

## Executed search bounds

Counts include explicit no-op controls, repeated candidates and horizons;
automatic baseline rows, observer replays and FCEUX replays are separate checks.
The rescue batches use E010's early-left movie; all other batches use R000.

| Batch | Entries | Branch / horizon | Inputs tested |
| --- | ---: | --- | --- |
| `controls-001` | 2 | 11950 / 12300 | R000 no-op and E010 early-left edits |
| `approach-jumps-001` | 495 | 12120 / 12280 | Independent and joint retiming/holds of the12145 and12168 hops |
| `approach-steering-001` | 505 | 12120 / 12280 | Eight horizontal/B masks, lengths1/2/4, starts12132–12212 step4 |
| `rescue-001` | 469 | 12120 / 12400 | E010 seed, continuous R/RB, fresh12166–12178 jump held8/16/24 |
| `rescue-release-001` | 229 | 12108 / 12400 | Seed's12103 hold12–26, earlier steering, selected12145 hop replacements |
| `approach-continuation-001` | 11 | 12120 / 13250 | Ten fraction-lead cases and no-op |
| `approach-adapt-001` | 591 | 12120 / 13250 | Five setups, wait-sequence shift−6…+6, wait-jump shift−4…+4 |
| `approach-contact-001` | 634 | 12120 / 13250 | First half of paratroopa-contact jump/wait adaptation grid |
| `approach-contact-002` | 634 | 12120 / 13250 | Second half of contact adaptation grid |
| `selected-continuation-001` | 5 | 12080 / 13250 | Four selected movies and no-op |

The [approach report](approach/README.md) and [rescue report](rescue/README.md)
contain exact parameter ranges and generators. No tested changed continuation
matched or beat13122; adaptation of contact and waiting inputs also failed.
All10 native batches passed baseline restoration and explicit no-op checks.

## Independent FCEUX checks and failure interpretation

Each selected movie and R000 was replayed from its original start in pinned
FCEUX2.8.0 (NTSC, old PPU), recording frames12080–13250. The independently captured
slots, fractions and directions match the native screen. The selected failures
are observed, not inferred merely from a missing target:

| Movie | Failure observed | LoseLife engine6 | Correct 8-3 ready |
| --- | --- | ---: | ---: |
| R000 | None in this interval | — | 13122 |
| Upper earlier | Below playfield12334 | 12590 | Missing by13250 |
| Lower phase lead | Below playfield12333 | 12589 | Missing by13250 |
| Early left rescued | Death animation12485 | 12700 | Missing by13250 |
| Early seed right | Below playfield12334 | 12590 | Missing by13250 |

A pit fall can remain engine8 and later enter LoseLife directly, without engine11.
Therefore a blank observer `death_frame` is **not evidence of survival**. Use the
added experiment-local `below_playfield_frame` and `lose_life_frame` fields too.
An initialized Bill disappearing before observed flight is labeled rejected;
the observer does not distinguish proximity erasure from offscreen erasure.

## Evidence and reproduction

- [results.csv](results.csv): selected candidates; run savings remain unmeasured.
- [evidence/run-summary.json](evidence/run-summary.json): counts, run hashes,
  seed/toolchain provenance and authoritative observer manifests.
- [evidence/validation.json](evidence/validation.json): five FCEUX replay manifests,
  accepted shots, first failure events and next-level results.
- [evidence/bill-events.csv](evidence/bill-events.csv) and
  [event-summaries.csv](evidence/event-summaries.csv): all initial-screen events.
- [evidence/fceux-checkpoints.csv](evidence/fceux-checkpoints.csv): compact independent
  Mario/cannon/enemy states; [sources.json](evidence/sources.json) pins scripts,
  selected movies, ROM and unchanged harness hashes.

Full run folders, generated configs, traces, screenshots and savestates remain
local-only under ignored `local/experiments/E013/`. No game binaries are committed.
From the repository root, use fresh output paths when repeating:

```sh
python3 scripts/try_inputs.py --config experiments/E013-bill-direction/observer-controls.json --out local/experiments/E013/repro-controls --timeout 180
python3 experiments/E013-bill-direction/observe.py --run local/experiments/E013/repro-controls --out local/experiments/E013/repro-controls-observed
python3 scripts/try_inputs.py --config experiments/E013-bill-direction/selected-continuation.json --out local/experiments/E013/repro-selected --timeout 180
python3 experiments/E013-bill-direction/inspect_fceux.py --movie experiments/E013-bill-direction/candidates/upper-earlier.fm2 --out local/experiments/E013/repro-fceux-upper
```

Repeat the last command with each selected FM2 and the R000 reference movie.
Run the approach and rescue generators as documented in their reports to rebuild
all input families. `summarize.py` rebuilds the committed aggregate from the
original named local runs; its assertions check exact half-pixel persistence,
upper33-pixel lead, baseline readiness, failed candidate arrivals and hashes.
The authoritative observer passes are `controls-observed-003`,
`approach-jumps-observed-002`, `approach-steering-observed-002`,
`rescue-observe-002` and `rescue-release-observed-002`; earlier passes lacked the
pit-failure fields and are not the committed evidence source.

## Follow-up: E014

[E014](../E014-slot-release/README.md) tested8,767 entries specifically targeting
slot1. Avoiding the Goomba stomp redirects the paratroopa toslot3, but the Goomba
clears12224 and cooldown remains2 at12223. Empty-slot setups stall Mario too far
left; no earlier accepted rightward lower Bill was found. Three FCEUX checks confirm the
constraints and failed next-level targets. See its source notes before repeating
these input families.
