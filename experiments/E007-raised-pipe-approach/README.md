# E007 — Change the earlier raised-pipe approach

**Result: no earlier next-room arrival in 3,298 explicit trial entries.** The
best time remains 16,354. Changing the earlier hops produced genuinely different
contact states, but none of the tested continuations improved arrival. A shorter
approach hold tied; a recovered earlier-first-hop route arrived one frame later.
Pinned FCEUX replay confirms the shorter-hold movie ties the full 17,868-frame
finish. The recovered route reaches the next room one frame late and fails to
reach water or the axe by frame 19,000 with its unchanged later inputs.

## Hypothesis and objective

Baseline [R000](../../records/R000-happylee-baseline/README.md), lead 1 from
[E006](../E006-baseline-profile/HYPOTHESES.md). The prior E003 search held the
16,135 approach jump fixed. Change this jump and the earlier 16,077 hop to find a
better contact height, fraction, facing or grounded frame at the raised pipe.
Then adapt the subsequent jump and pipe continuation rather than reject a new
setup solely because the old continuation fails.

The source's `LandPlyr` / `CheckForJumping` / `ImpedePlayerMove` branches make
landing geometry and a fresh A edge relevant. Collision can zero stored speed
without clearing all fractional state, so an X lead need not produce an
acceleration lead. See the [verified game-code guide](../../docs/GAME_CODE.md).

Primary objective: first correct next-room control-ready state before **16,354**,
using the same destination predicate as E003: world7/level3, mode1/task3, engine8,
castle type3, area pointer101, entrance12, Mario X page12. A contact-state lead is
only diagnostic. A full-run improvement requires calibrated FCEUX verification.

## Defined search and exact bounds

Plans were committed at `d7c35d8`; source/config hashes are in
[run-summary.json](run-summary.json). Because six experiments ran in parallel,
the working tree was dirty during execution; exact config and driver hashes are
retained. Shared `scripts/try_inputs.py` and `.lua` were unchanged.

All trials branch after **16,070** R000 FM2 rows. Only controller1 masks change;
reset/controller2/original later inputs are preserved. Opposite directions are
allowed. No game RAM writes, insertion/deletion or random search.

1. **Earlier-hop geometry:** union of three tuple sets `(first start, first hold,
   second start, second hold)`: `(16077,32,16127..16141,{8,12,16,20,24,25,28,32})`;
   `(16073..16081,{24,28,32,36},16135,25)`; and
   `({16073,16075,16077,16079,16081},{24,28,32,36},
   {16129,16132,16135,16138,16141},{20,25,30})`.
   Deduplicate, include the exact baseline tuple, and require second start+hold
   ≤16163 so A is released before the old walljump. This gives **326 tuples plus
   a no-op**. Only A changes during rows16071–16163; directional/B bits retain the
   baseline. Run the same327 entries at contact horizon16163 and arrival16400.
2. **Inspect contact states:** an experiment-local, read-only logger replays25
   distinct viable-looking states selected from contact RAM, plus baseline.
   Selected state fields are defined in `summarize.py`; full local trace retains
   all rows. Contact selection requires X page9, X≥108, Y≤120 and Y high byte1;
   duplicates use player state/facing/direction/position/speed/vertical state.
   This is diagnostic selection, not proof that other states cannot succeed.
3. **Adapt continuation:** four seed tuples: baseline; `(16075,32,16135,25)`;
   `(16076,32,16135,25)`; `(16077,32,16134,24)`. Brake omitted or moved to
   16155–16158; walljump16162–16165; A hold1/2; jump mask A/RA/LRA; Right after
   release; seven LR frames starting jump+7..11; two neutral frames then Down.
   Explicitly replace rows16162–16200 with this continuation. **2,400 tuples plus
   three no-op controls**, split across three batches; all evaluate through16400.
4. **Recover changed geometry:** the three changed seeds, brake16155–16158,
   jump16164/16165, hold2, A/RA, LR start jump+12..16, otherwise the same
   continuation. **240 tuples plus a no-op**, through16400. This tests whether
   later entry can recover a route, not just whether an early fixed Down fails.

Total: **3,298 explicit entries**, **2,962 distinct exported movies**, plus six
separate harness baseline rows. Contact and arrival batches intentionally reuse
movies. Diagnostic traces are additional replays, not new input trials.

## Results

| Batch | Entries | Target observations among explicit entries |
| --- | ---: | --- |
| Contact-only | 327 | No target configured; RAM after16163 |
| Original late continuation | 327 | 4 tied16354; 323 missing by16400 |
| Adaptive continuation, three batches | 2,403 | 7 tied16354; 2,396 missing by16400 |
| Later recovery | 241 | 1 tied control; 6 each at16355–16359; 210 missing |

Counts include repeated controls and exact-baseline grid tuples. Missing targets
are bounded failures to arrive, not impossibility. Each batch's baseline restore
check passed. [screening.csv](screening.csv) preserves compact observations;
[contact-states.csv](contact-states.csv) preserves all contact snapshots. End-state
positions in screening.csv are at each batch's horizon, not the target event.

A useful mechanism result is visible in the [selected contact traces](contact-traces.csv):

| Approach | X at16163 (page9 low coordinate) | Force / facing | Later effect with original continuation |
| --- | ---: | --- | --- |
| Baseline | 115.1875 | 248 / left | Pipe entry16184 |
| First hop two frames earlier | 115.3750 | 40 / left | X131.75 at16184; misses original entry |
| First hop one frame earlier | 115.5625 | 40 / left | MovingDir becomes3 during grounded LR; speed/force zero; stalls near edge |
| Second hop one frame earlier, hold24 | 115.6250 | 252 / right | Slower acceleration/contact; fails to enter |
| Original second hop, hold24 instead of25 | 115.1875 | 248 / left | Ties baseline contact and entry |

Thus the farther-right contact states are **not automatically better**. Facing,
fractional force, and grounded LR behavior explain why an apparently improved
position can lose the continuation. The trace observes post-frame RAM; it does
not instrument the exact collision scratch bytes or prove every causal branch.
No selected changed approach reached a useful grounded contact before the
baseline's16163 in this inspected set.

The two retained movies are diagnostic:

- `candidates/approach-hold24-tie.fm2`: releases A at16159, one row earlier;
  arrival16354. This alone is no gain or useful new setup.
- `candidates/earlier-first-hop-one-late.fm2`: first hop16075, brake16155,
  walljump16164, LR begins16176, Down16185; arrival16355. It demonstrates that
  adapting the continuation can recover the changed geometry, but at a cost.

[results.csv](results.csv) records zero full-run gain for the verified tie; the
failed continuation has no full-run score. No record is promoted. The source hypothesis remains open outside
these bounds: we did not exhaust arbitrary earlier directional/B histories,
multiple contact cycles, independent variable-length LR and pipe pulses, or all
possible trajectories. Stop this bounded search rather than repeat its late grid.

## Independent FCEUX checks

Both selected movies were replayed from the original start in pinned FCEUX2.8.0,
NTSC/original PPU, through frame19000. Their hashes match the committed movies.

| Event | Shorter-hold tie | Earlier-first-hop recovery |
| --- | ---: | ---: |
| Next-room control-ready | 16354 | 16355 |
| Water control-ready | 16719 | Not reached by19000 |
| Internal axe | 17867 | Not reached by19000 |
| Displayed axe endpoint | 17868 | Unmeasured |
| Late ending completion | 18757 | Not reached by19000 |

The tie's captured frames17867–17869 are byte-identical to E001's previously
visually calibrated baseline. [Tie validation](validation-tie.json),
[late-route validation](validation-late.json), and
[trace checkpoints](validation-checkpoints.csv) retain the evidence. The failed
continuation is a bounded replay result, not proof that this altered approach
cannot finish with a rebuilt suffix.

Reproduce either check with `scripts/measure_timing.py --movie` followed by its
committed candidate path, `--out` pointing to a fresh local directory, and
`--limit 19000`.

## Reproduce

Use fresh local paths and the pinned setup. Generate contact/arrival configs:

```sh
python3 experiments/E007-raised-pipe-approach/generate.py --end 16163 --out local/experiments/E007/repro-contact.json
python3 scripts/try_inputs.py --config local/experiments/E007/repro-contact.json --out local/experiments/E007/repro-contact --timeout 180
python3 experiments/E007-raised-pipe-approach/generate.py --end 16400 --out local/experiments/E007/repro-arrival.json
python3 scripts/try_inputs.py --config local/experiments/E007/repro-arrival.json --out local/experiments/E007/repro-arrival --timeout 180
python3 experiments/E007-raised-pipe-approach/adapt.py --out local/experiments/E007/repro-adapt-configs
python3 experiments/E007-raised-pipe-approach/adapt.py --late --out local/experiments/E007/repro-recovery-configs
```

Run each generated batch JSON with `scripts/try_inputs.py` into its own new
output directory. `inspect.lua` accepts `E007_JOB` pointing to a generated contact
`job.lua`, `E007_SELECTION` pointing to this folder's `inspect-selection.lua`, and
`E007_TRACE` for a new CSV. Run it with `external/nesl/build/nesl`; it changes
controller inputs and restores emulator states but never writes game RAM.
`summarize.py` rebuilds compact evidence from the original local output paths.
