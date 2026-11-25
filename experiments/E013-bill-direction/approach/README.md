# Post-load approach and continuation families

E013's approach search found two local effects worth retaining: an upper Bill
22 frames earlier, and a lower Bill half a pixel farther ahead at the same
spawn time. Neither became a next-level improvement in the tested continuations.
No shared harness files changed. The plan was committed at `dd34d4b` before trials.

## Executed bounds

All batches branch after frame 12120 of R000. Frame numbers below use the existing
harness's one-based FM2 input / after-frame observation convention. Entries include
explicit no-op and unchanged controls; the harness's additional automatic baseline
row is excluded. Across the six batches there are **2,870 explicit entries and
2,717 distinct candidate movie hashes**, including R000-equivalent controls.

| Batch | Entries | Horizon | Tested input family |
| --- | ---: | ---: | --- |
| `approach-jumps-001` | 495 | 12280 | A12145 start ±3 / hold 1–12; A12168 start ±3 / hold 1–20; joint first hold 2–7 with second start ±2 / hold 3–11; one no-op |
| `approach-steering-001` | 505 | 12280 | Starts 12132–12212 step 4, lengths 1/2/4, horizontal/B replacements R, RB, L, LB, LR, LRB, B, or neutral; one no-op |
| `approach-continuation-001` | 11 | 13250 | Ten lower-Bill fraction setups with the original continuation, plus one no-op |
| `approach-adapt-001` | 591 | 13250 | Five setups × wait-sequence shifts −6…+6 × first wait-jump shifts −4…+4, plus five unchanged setups and one no-op |
| `approach-contact-001` | 634 | 13250 | First half of contact grid below, plus three unchanged setups and one no-op |
| `approach-contact-002` | 634 | 13250 | Second half of contact grid below, plus the same four controls |

The jump family preserves original directional/B input. The steering family
preserves original A and vertical input. Original jump holds are 4 frames at
12145 and 7 at 12168. Direction 1 in the event table means right; direction 2
means left.

The five waiting adaptations start from `p12148-l-n1`, `p12168-l-n1`,
`p12172-l-n2`, `p12192-l-n4`, and `j12145-s3-h9`. They shift the original
12275–12500 brake/wait/approach sequence and independently shift its six-frame
A pulse starting at 12318. For positive sequence delays, the original lead-in
inputs remain until the delayed sequence starts; this is not a pure translation
of every input in that interval.

The contact grid starts from `p12168-l-n1`, `p12148-l-n1`, and
`j12145-s3-h9`. It changes the earlier paratroopa-contact A pulse at 12248:
start ±3 and hold 1, 2, 4, 8, 12, 16, 20, 21, 22, 24, 26, or 28 frames, combined
with wait-sequence shifts −2…+2. That gives 3 × 7 × 12 × 5 = 1,260 tuples,
split into two batches of 630. Here positive wait delays use neutral input in
the newly opened lead-in interval. Other original button bits are retained.

## Local findings and downstream result

The initial batches deliberately have no single-slot target. E013's read-only
event observer follows all three cannon-capable slots, distinguishing spawn,
direction selection, immediate rejection, and Mario's state through frame 12280.
The original motivation was slot reassignment: the baseline slot 1 Goomba changes
state at 12159 and clears at 12199, then a paratroopa occupies slot 1 at 12208.
A free slot 1 can sample cannon 3 at 12223, one frame before baseline slot 0's
lower initialization at 12224. **These approach grids did not produce an earlier
accepted rightward lower Bill.**

| Setup | Cannon | Spawn / direction frame | Direction | Difference from R000 |
| --- | --- | --- | --- | --- |
| R000 | Lower, Y184 | 12224 / 12225 | Right | Reference |
| `p12168-l-n1` and nine related steering cases | Lower, Y184 | 12224 / 12225 | Right | Same spawn; first movement is X3058 + 0/256 instead of X3057 + 128/256, a half-pixel lead |
| R000 | Upper, Y152 | 12250 / 12251 | Right | Reference |
| `j12145-s3-h9` | Upper, Y152 | 12228 / 12229 | Right | 22 frames earlier |
| `j12145-s3-h9` | Lower, Y184 | 12232 / 12233 | Right | 8 frames later |

The ten fraction cases are L/LB for one frame at 12148, L/LB for one or two
frames at 12168, L/LB for two frames at 12172, and L/LB for four frames at 12192.
They leave the reused enemy slot's horizontal movement fraction at 128 rather
than 0. The cannon initializer retains that fraction. This is a trajectory-phase
change, not increased Bill speed or earlier initialization. Mario is also behind
R000 at spawn, so the projectile lead alone is not a route improvement.

**All changed downstream trials miss the correct 8-3 control-ready target by
13250.** Each automatic baseline and explicit no-op reaches it at 13122; no
changed candidate matches or beats it. All six runs pass the shared harness's
baseline restore check. The initial two batches intentionally have no target,
so their empty target columns do not mean failed level transitions.

The unchanged fraction setup `p12168-l-n1` illustrates why continuation matters.
At frame 12280 Mario is X3239.25 / Y90, after altered paratroopa contact. By
12318 he is still falling at Y196; by 12350 his Y page is 2. The original wait
jump did not recover the landing. The early upper setup similarly continues
falling beyond the visible playfield under the old continuation. A wrapped low
Y byte or engine value 8 is not enough to call such a state alive or successful.
The later FCEUX audit also observes LoseLife (engine 6), without requiring a
preceding death-animation engine 11. Blank `death_frame` alone must not be
interpreted as survival; use below-playfield and LoseLife observations too.
The two adaptive grids tried repairing contact and waiting timing, but these
bounded families did not produce a viable 8-3 continuation. They do not rule out
a newly designed route for either retained state.

The target requires world 7, level 2, operating mode/task 1/3, player engine 8,
area type 1, area pointer 33, and entrance page 8. Local spawn gains are not
counted as saved completion time. Headless observations are screening evidence;
E013's parent report records the separate FCEUX checks and overall outcome.

## Evidence and reproduction

- `run-summary.json`: six native run/config/result hashes, generator hashes,
  baseline restore status, explicit counts, authoritative event-observer manifests,
  and read-only probe manifests.
- `screening.csv`: all 2,870 explicit result rows, including correct-route target
  frames and final RAM hashes. Initial rows have no target by design.
- `selected-bill-events.csv`: baseline, early upper setup, and all ten fraction
  setups from the E013 all-slot event observer.
- `landing-checkpoints.csv`: selected checkpoints from unchanged fraction and
  early upper continuations. Full probes and generated candidate movies remain
  under ignored `local/experiments/E013/` paths identified in the manifest.

Run from the repository root. Output paths must be fresh; replace suffixes when
repeating a run. Generators refuse to overwrite an existing config.

```sh
python3 experiments/E013-bill-direction/approach/generate.py --family jumps --out local/experiments/E013/approach-jumps.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-jumps.json --out local/experiments/E013/approach-jumps-001 --timeout 180
python3 experiments/E013-bill-direction/approach/generate.py --family steering --out local/experiments/E013/approach-steering.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-steering.json --out local/experiments/E013/approach-steering-001 --timeout 180
python3 experiments/E013-bill-direction/approach/continue.py --out local/experiments/E013/approach-continuation.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-continuation.json --out local/experiments/E013/approach-continuation-001 --timeout 180
python3 experiments/E013-bill-direction/approach/adapt.py --out local/experiments/E013/approach-adapt.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-adapt.json --out local/experiments/E013/approach-adapt-001 --timeout 180
python3 experiments/E013-bill-direction/approach/adapt_contact.py --part 0 --out local/experiments/E013/approach-contact-0.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-contact-0.json --out local/experiments/E013/approach-contact-001 --timeout 180
python3 experiments/E013-bill-direction/approach/adapt_contact.py --part 1 --out local/experiments/E013/approach-contact-1.json
python3 scripts/try_inputs.py --config local/experiments/E013/approach-contact-1.json --out local/experiments/E013/approach-contact-002 --timeout 180
```

`observe.py` in E013's parent directory produces the two `approach-*-observed-002`
event runs. The two landing probes reuse unchanged
`experiments/E010-cannon-history/probe.py` on the selected movies; their manifests
record frame ranges, movie hashes, worker hashes, and trace hashes. After those
outputs exist, `python3 experiments/E013-bill-direction/approach/summarize.py`
regenerates compact evidence and verifies all six saved configs match their
current generators exactly. Its run list uses the recorded output paths above.
