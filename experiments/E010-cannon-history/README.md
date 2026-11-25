# E010 — Test cannon history and enemy availability in 8-2

**Result: no earlier 8-3 arrival in 1,215 explicit trial entries.** One changed
jump made the monitored lower-cannon Bullet Bill initialize **25 frames earlier**,
but Mario was far behind, the Bill traveled left, and the candidate died later.
This is a code-behavior effect, not 25 frames saved. An extended earlier A hold
retained the baseline's 13,122-frame next-level arrival.

## Hypothesis and scoring

Baseline [R000](../../records/R000-happylee-baseline/README.md); lead 4 from
[E006](../E006-baseline-profile/HYPOTHESES.md). Change earlier movement and enemy
history so the final cannon produces a useful Bill sooner. Score **8-3 control
ready before 13,122**, including the ending sequence and frame-rule gate. Bill
initialization is a diagnostic; it is not necessarily a usable trajectory or a
level gain.

The source provides two concrete dependencies:

- `SetupCannon` cycles six position records without clearing their cooldowns.
  Earlier cannon usage can therefore affect the newly loaded cannon's timer.
- `ProcessCannons` samples a cannon only for a free enemy slot among slots 2,1,0.
  Occupied slots skip both spawning and timer decrement. The timer decreases
  only on an eligible sample of that record; it is not a simple count of elapsed
  frames and can be sampled more than once in a frame. A permitted zero-timer
  spawn attempt resets it to 14. Bullet initialization subsequently checks
  proximity/offscreen conditions and chooses direction relative to Mario.

These facts are from the byte-identical disassembly's `prg.asm:3694` and
`:5665–5755`, pinned in the [game-code reference](../../docs/GAME_CODE.md).

## Bounded experiment

The six-lead plan was committed at `d7c35d8`. Shared input harness and timing tools
were unchanged. All input changes affect **A only**; original directional/B bits,
controller 2, reset commands and later movie input alignment are preserved. No
RAM writes, random search, insertion or deletion. The ignored bulk outputs and
[run-summary.json](run-summary.json) retain exact config/movie/ROM/runner/driver
hashes. Parallel work made the working tree dirty during these runs.

**Later approach family:** branch after 11950. Independently replace one original
jump pulse at a time, shifting its start by −8..+8 frames:

| Original A start / hold | New hold lengths |
| --- | --- |
| 11981 /22 | 1,4,8,13,22,30 |
| 12039 /1 | 1,2,4,8,16,24 |
| 12102 /13 | 1,4,8,13,20,28 |

This gives 306 tuples plus a no-op. Evaluate the same 307 entries twice:

1. `bill-001`, through 12260: first **slot0** lower-cannon initialization, requiring
   world 7/level 1, enemy flag 1, ID 51, state 0, page 11:X240, Y184. This is deliberately
   a specific baseline event; it does not measure the earliest Bill in every slot.
2. `level-001`, through 13250: world 7/level 2, mode 1/task 3, engine 8, area type 1,
   pointer 33, entrance 8, identifying the intended next-level control-ready state.

**Earlier history family:** branch after 11750; independently shift A pulses at
11777/22,11852/21,11885/1 or11917/18 by −2..+2; test holds 1..30. This yields 600 tuples
plus a no-op, evaluated through 13250 against the same next-level target. Extending
A can merge with other original A inputs; the generator preserves all other
original inputs rather than synthesizing a replacement route.

**Observation:** `probe.py/.lua` replay baseline and the early-Bill movie from
power-on, logging player, camera, all six cannon records/timers, enemy slots and
RNG bytes. They read RAM only. These are additional diagnostic replays, not
additional input trials. No altered final bounce continuation was needed to
establish the early-Bill case's failure: it already travels left while Mario is
stalled well behind the cannon and enters the death engine before the original
bounce setup. A completely redesigned surviving route is outside this grid.

Total: **1,215 explicit entries**, **900 distinct exported movies**, plus three
separate harness baseline rows. The two horizons intentionally reuse 307 movies.

## Measured outcomes

| Batch | Explicit entries | Observations, including repeated controls |
| --- | ---: | --- |
| Lower-cannon initialization | 307 | 4 at 12224; 1 at 12199; 302 missing by 12260 |
| Next-level arrival, later approaches | 307 | 4 at 13122; 303 missing by 13250 |
| Next-level arrival, earlier history | 601 | 6 at 13122; 595 missing by 13250 |

All three restoration checks passed. No-op movies are byte-identical to R000,
and their final RAM matches the separate baseline. Missing targets are bounded
failures, not impossibility. The only changed movie tying the next level in the
earlier family adds A at 11935; its final 2 KiB RAM also matches baseline at 13250.
[screening.csv](screening.csv) contains compact observations for every entry.

The [cannon metrics](cannon-metrics.csv) and [probe checkpoints](probe-checkpoints.csv)
make the longer-range dependency concrete:

| Observation | Baseline | Earlier-Bill candidate |
| --- | ---: | ---: |
| Final cannon records 2/3 load | 12108 | 12108 |
| Upper/lower record timer immediately before → after load | 8→8 /5→5 | 8→8 /5→5 |
| Slot0 lower-cannon Bill initialization | 12224 | **12199** |
| Mario X at initialization | 3101.4375 | 2914.6875 |
| Bill direction on following frame | Right | Left |
| Death engine first observed | None in probe | 12219 |
| Intended 8-3 arrival by 13250 | 13122 | Missing |

At load, the final cannons replace records previously assigned to earlier
locations. The timer persistence directly corroborates the source. **The
candidate does not change these inherited starting values.** Its enemy-slot
history differs after load: slot occupancy first diverges at 12131; the lower
cannon cooldown first diverges at 12181. The observed RNG bytes stay identical
through 12432, so arbitrary RNG reseeding does not explain the early shot.

The baseline lower Bill is initialized at world X3056, with Mario already to its
right; the changed candidate remains around X2914. It consequently points the
other way. The trace shows the candidate entering the death engine at 12219 but
does not prove that this particular Bill caused the death. In the baseline,
slot0's Bill enters defeated state 32 at 12471 while Mario has upward velocity,
consistent with the eventual bounce. Earlier initialization by itself does not
reproduce that geometry.

The two retained movies are:

- [early-bill-left.fm2](candidates/early-bill-left.fm2), `j12102-dp1-h20`: remove A
  at 12102 and add A at 12115–12122, producing a 12103–12122 pulse. No other button or
  movie-header bytes change. Its initialization lead is a diagnostic only.
- [hold19-tie.fm2](candidates/hold19-tie.fm2), `j11917-dp0-h19`: add A at 11935, its
  sole changed row. Arrival ties 13122; full pinned FCEUX replay also ties 17868.

The tie was independently replayed from power-on in pinned FCEUX. It reaches
8-3 at 13122, water at 16719, the internal axe at 17867, displayed endpoint 17868,
and late ending 18757. All six captured finish images are byte-identical to the
previously calibrated E001 baseline. [validation.json](validation.json) records
movie/tool/trace/image hashes; [validation checkpoints](validation-checkpoints.csv)
retain the selected states. Reproduce with `scripts/measure_timing.py --movie
experiments/E010-cannon-history/candidates/hold19-tie.fm2 --out
local/experiments/E010/repro-fceux-tie --limit 19000`.

[results.csv](results.csv) records zero full-run gain for the verified tie and
leaves savings unmeasured for the failed early-Bill movie. No record is promoted. The negative result is limited to these isolated jump
changes and the retained later input sequence. It does not establish that all
cannon histories are invariant or that a useful earlier Bill is impossible.
Joint enemy/camera manipulation, different earlier cannon usage, and rebuilding
a surviving bounce for another trajectory remain open.

## Reproduce

Use fresh config/output paths with the pinned assets:

```sh
python3 experiments/E010-cannon-history/generate.py --horizon bill --out local/experiments/E010/repro-bill.json
python3 scripts/try_inputs.py --config local/experiments/E010/repro-bill.json --out local/experiments/E010/repro-bill --timeout 180
python3 experiments/E010-cannon-history/generate.py --horizon level --out local/experiments/E010/repro-level.json
python3 scripts/try_inputs.py --config local/experiments/E010/repro-level.json --out local/experiments/E010/repro-level --timeout 180
python3 experiments/E010-cannon-history/generate.py --family earlier-history --horizon level --out local/experiments/E010/repro-earlier.json
python3 scripts/try_inputs.py --config local/experiments/E010/repro-earlier.json --out local/experiments/E010/repro-earlier --timeout 180
python3 experiments/E010-cannon-history/probe.py --out local/experiments/E010/repro-baseline-probe
python3 experiments/E010-cannon-history/probe.py --movie experiments/E010-cannon-history/candidates/early-bill-left.fm2 --start 12090 --end 12500 --out local/experiments/E010/repro-early-probe
```

`summarize.py` rebuilds the compact catalog from the original local output paths.
The custom probe remains inside this experiment because cannon/enemy-history
observation is specific to this hypothesis; it does not change the shared harness.

## Follow-up: E013

[E013](../E013-bill-direction/README.md) extends this setup with3,575 input entries,
all-slot firing observations and independent FCEUX checks. It confirms an upper
shot22 frames earlier, a lower shot half a pixel ahead at unchanged timing, and a
rightward continuation from this early-left seed at a later firing time. None
reached8-3 earlier. Its retained movies and slot1-at12223 target provide the next
starting point; do not repeat these bounded grids without a new setup variable.
