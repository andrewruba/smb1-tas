# One grounded wait before the low flag grab

The finite source model finds **no castle arrival by1414** after a one-frame
grounded wait and a Y164 grab on1289. All36 surviving modeled grabs retain
moving2. The best reaches X3265.625 on1414 and the castle threshold on1415.
The source-predicted lower clock369 would cancel that one-update delay, leaving
the task4/timer6 gate at1817 rather than improving it.

This is source-only arithmetic with independently reviewed ordering and existing
trace checks. No delayed-grab movie was emulated, and no new gameplay history or
finish gain is claimed. It extends the earlier [fixed-jump audit](source-phase-audit.md)
by exactly one grounded update, rather than modifying that frozen calculation.

## Predefined finite domain

Start after1281 at the exact baseline X3155.9375/Y161, state1, raw/cache40,
facing1/moving1, collision255, RunningSpeed40 and RunningTimer0. Force takes
all64 residues0,4,...,252, using the source-reachable capped preparations
described in the earlier audit. There is **no upstream X-loss axis** here.

Require the original early Y/contact schedule through floor ground1285. Wait
grounded atY176 on1286, press fresh A only on1287, then require Y172/168/164 on
1287/1288/1289 and first grab on1289. The input domain is:

- Every neutral/Right/Left/LR mask on1282–1285 and1287–1289.
- All32 combinations of LR, B, Up and Down on grounded1286. A, Start and
  Select are absent on that update.

This is `64 × 4^4 × 32 × 4^3 = 33,554,432` Cartesian source sequences before
pruning/deduplication. Other A timings, multiple waits, new heights, losses or
alternate terrain are excluded. Departures from the prescribed height/contact
schedule are rejected from this domain, not described as globally unplayable.

## Grounded ordering and retained automatic state

The [model](delayed-wait/model.py) follows verified `prg.asm`4357–4390,
4702–4750 and4993–5141 in this order:

1. Grounded Down+LR filters effective LR/UD to zero; unfiltered SavedJoypadBits
   remain available to the animation/skid routine.
2. `X_Physics` selects cap/friction from the **old** facing, moving direction,
   cache and RunningSpeed. A matching grounded B request can choose running
   friction and reset RunningTimer.
3. `GetPlayerAnimSpeed` compares unfiltered saved LR against moving direction.
   At low cache, a mismatch can reset raw speed and force and copy old facing
   into moving direction. Matching LR can instead clear RunningSpeed.
4. Ground facing updates from the filtered LR; the already selected friction
   then updates speed/force, followed by movement and background collision.

Fresh A1287 sets state1 before its physics dispatch, so the grounded skid path
does not repeat on the jump. B/UD on the other airborne updates add no distinct
horizontal case; Down on the fresh jump can clear LR before jumping and maps
to the included neutral case. The small-player floor/flag tiles cannot enter a
pipe. Start/Select and other A schedules remain excluded.

The model retains force, cache, facing, moving direction, RunningSpeed and
RunningTimer. Pole placement then forces facing1 and clears raw speed/force.
The known two24-frame switches add18px and leave facing2; RunningTimer expires
before walking. Forced-Right walking is evaluated through its77th update,
frame1414 for the delayed grab, against the integer3267 castle threshold.
Its horizontal calculation matches existing walking traces; it is not a full
simulation of the clock, ending tasks, vertical motion, enemies or loading.

## Validation and outcome

Before enumeration, the model matches **1,000 existing values**:

| Comparison | Values |
| --- | ---: |
| Four E047 contact histories, seven updates each, ten fields | 280 |
| Six observed grounded updates1086,1176,1337–1340, eight fields | 48 |
| Baseline77 walking updates plus seven retained E047 updates, eight fields | 672 |

A separate agent reran these checks and reviewed filtering, physics-before-skid,
force reset, facing and collision order. The calculation expands27,711 modeled
states, evaluates144,668 mask transitions and accepts86,125 before merging equal
modeled successors. The [compact results](delayed-wait/results.json) preserve
per-frame counts, validation counts and witnesses. None of those counts denotes
emulator trials or full-machine state equivalence.

| Surviving automatic state | Best X on1414 | Castle1414 gate |
| --- | ---: | --- |
| RunningSpeed40, moving2 | 3265.625 | Missed by1.375px |
| RunningSpeed0, moving2 | 3263.875 | Missed by3.125px |
| Moving1 | No surviving grab | Not reached |

The best result needs no extra force preparation. Starting from R000's force80,
keep its inputs through1285, replace1286 withLeft, move the single A press to
1287 with neutral horizontal input, leave1288 neutral, and pressRight1289.
GroundedLeft resets force and leaves raw−1/force48/facing2/moving2. Neutral jump
and coast preserve raw−1; maskedRight1289 reaches raw0 and therefore preserves
moving2. The predicted grab is X3161.3125/Y164/cache0/RunningSpeed40.
Its unimpeded1415 walk position3267.125 reaches the castle one update late.
The lower-clock arithmetic is thus a diagnostic tie, not a promising gain.

## Reproduce without gameplay

```sh
python3 experiments/E047-flag-moving-direction/delayed-wait/model.py
```

Default execution reads the pinned sources/evidence, reruns the calculation and
checks its existing results without writing. `--write` regenerates only the
compact results. Eight source/evidence hashes and the script hash are preserved
in the results; they include the verified source/listing and existing E017/E025/
E047 traces. Required raw traces remain ignored local files. The decisive source
hash is `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`;
the E047 contact trace hash is
`3739690499ffdfdc513bd529de413a60f6be39a1b70c7c645f4f0383eba5db75`.
