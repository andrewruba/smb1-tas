# E002 — Improve the 8-4 turn-back wrong warp

**Status: active.** Baseline: [R000](../../records/R000-happylee-baseline/README.md).
The first batch is complete; a paired control batch is defined below. No improvement is claimed.

## Hypothesis and objective

Earlier braking, a different Left+Right pulse, or a slightly different jump
start may let Mario reverse direction sooner while still scrolling far enough
to load the underwater destination. A widened Down-input window allows a
quicker return to produce earlier pipe entry. The payoff is arrival in the
correct underwater section, after its entry animation, not peak X or turn time.

Final 8-4 offers individual-frame opportunities, though this particular pipe
transition must be measured rather than assumed to save time continuously.
The known baseline's prior improvement involved this turn; see the
[trick reference](../../docs/WR_TRICKS.md).

## Reproduction and search bounds

- Original unmodified reference FM2; SHA-256 is enforced by `generate.py`.
- Start from its original reset sequence in pinned nesl/QuickNES. Branch after
  **16,460 input rows**, before the last approach jump; evaluate through row
  **16,800**. Frame numbers here are 1-based FM2 rows, not a new timing metric.
- Rebuild controller 1 during rows **16,483–16,520**: neutral until Left braking
  begins; then Left except one Left+Right pulse and five Left+A frames.
- Braking start: **16,485–16,496**. LR pulse: **16,498–16,505**. Jump start:
  **16,500–16,506**. Require pulse before jump: **420 combinations**.
- Overlay Down on the original input masks during **16,540–16,560**, preserving
  their other buttons. Other rows and controller 2 remain unchanged.
- Add one no-op: **421 explicit trials**. The grid case
  `b16491-p16502-j16503` retains the original braking/jump timing, so it serves
  as a Down-window-only control. Trials are deterministic; there is no random
  seed, adaptive search, or input insertion/deletion.
- Target: world 7, level 3, game mode 1/task 3, water area type 0, engine
  routine 8, AreaPointer `$0750=2`, EntrancePage `$0751=0`. E001 measured this
  post-frame state at row 16,719; player control starts on the following frame.

Commands from the repository root, after committing the defined problem:

```sh
python3 experiments/E002-8-4-turnaround/generate.py \
  --out local/experiments/E002/search.json
python3 scripts/try_inputs.py \
  --config local/experiments/E002/search.json \
  --out local/experiments/E002/run-001
```

Use new config/output paths when rerunning. The harness records the source
commit, script/input/tool hashes, ROM hash, trial observations, and candidate
movies. Keep the generated batch output local; retain compact findings and only
selected candidates here. Read [the harness guide](../../docs/HARNESS.md).

## Results and interpretation

`results.csv` is intentionally header-only until the batch runs. Record the
tested source commit, exact result counts, baseline and candidate arrival rows,
and any useful alternate states. Earlier local turning alone is not success.

The unchanged downstream swim inputs start at row 16,720 and could absorb an
earlier arrival. A promising sectional candidate therefore needs its later
inputs aligned to the earlier arrival and a complete FCEUX replay using E001's
calibrated timing convention before it can count as a full-run gain. Do not
promote merely because the headless target fires sooner.

This grid holds the preceding route and later return hop mostly fixed. A
negative result only rules out an improvement within these tested bounds; it
does not rule out longer camera setup, another jump duration, or a new route.

## First batch and paired follow-up

The wide-Down batch tested all 421 trials. No-op reached readiness at 16,719;
three modified trials reached it at 16,720 or 16,722. The other 417 did not
reach the target by 16,800. See `screening-wide.csv` and `wide-run.json`.
The original-turn-timing/Down-window-only control was one frame slower.

To isolate that Down-window effect, run the identical 420 turn variations with
all original pipe inputs preserved, plus a no-op (421 trials). This paired batch
is bounded by the same branch, frame windows, target, and horizon; it adds no
new search dimensions. Generate with `--down-window original` into
`local/experiments/E002/search-original.json` and run into `run-002`.
