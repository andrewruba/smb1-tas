# Earlier history composed with slot-3 paratroopa routing

Before trials: use E013's `upper-earlier.fm2`, SHA256
`986f292403d121f634aad1fa06b731cacccc55d60bf50bd4161039ba3c7d22db`.
Its 9-frame A hold from12145 skips the slot1 Goomba stomp, sending the paratroopa
to slot3 at12208. However, slot1 clears only12224 and cannon3 timer remains2 at12223.
Seek altered earlier cannon cooldown and slightly earlier natural Goomba clearance,
while retaining Mario far enough right to accept a useful rightward shot.

## Fixed bounds

All batches branch11750 and end12280 with no single-slot target. Preserve the
seed's A12145 hold9. No-op means this seed, not R000. Every batch additionally
includes an R000 control that removes only the seed's added A12149–12153.

- Independently retime each A hold at11777 (original22),11852 (21),11885 (1),
  11917 (18),11981 (22),12039 (1),12102 (13): start shift−2…+2, hold1…30.
  Preserve other buttons. This makes1050 variants, split into two consecutive
  parts of525 with two controls each:527 +527 entries.
- Steering starts11760–12120 step12; lengths1/2/4; horizontal/B masks R,RB,L,LB,
  LR,LRB,B,neutral; preserve A and vertical bits.744 variants plus two controls
  makes746 entries.

Total1800 explicit entries, including repeated controls; automatic baseline rows
and read-only observer reruns are not additional input variants. Shared harness
unchanged. No game RAM/ROM edits. These short screens do not measure 8-3 arrival;
selected states need later continuations and independent FCEUX verification.

## Reproduce

Run from repo root, using fresh output names:

```sh
python3 experiments/E014-slot-release/earlier/generate.py --family hops --part 0 --out local/experiments/E014/earlier-hops-0.json
python3 scripts/try_inputs.py --movie experiments/E013-bill-direction/candidates/upper-earlier.fm2 --config local/experiments/E014/earlier-hops-0.json --out local/experiments/E014/earlier-hops-001 --timeout 180
python3 experiments/E014-slot-release/earlier/generate.py --family hops --part 1 --out local/experiments/E014/earlier-hops-1.json
python3 scripts/try_inputs.py --movie experiments/E013-bill-direction/candidates/upper-earlier.fm2 --config local/experiments/E014/earlier-hops-1.json --out local/experiments/E014/earlier-hops-002 --timeout 180
python3 experiments/E014-slot-release/earlier/generate.py --family steering --out local/experiments/E014/earlier-steering.json
python3 scripts/try_inputs.py --movie experiments/E013-bill-direction/candidates/upper-earlier.fm2 --config local/experiments/E014/earlier-steering.json --out local/experiments/E014/earlier-steering-001 --timeout 180
```

## Outcome

All three batches and their read-only observation replays completed with restore
checks passed: **1,800 explicit entries / 1,698 distinct full movie hashes**.
The no-op movie hash matches the upper seed and the explicit restoredR000 hash
matches the published reference in every batch. Equivalent/no-op parameter
tuples and repeated controls remain in the count.

No noncontrol entry accepted a rightward lower Bill before12233, the same as
the upper seed; restoredR000 controls accept it at12225. Some changed early
inputs fail much earlier in the level, so an empty slot by itself is misleading.
The farthest Mario position among entries with slot1 empty at12223 was
**X2930.8125**, far left of the desired cannon approach. No such empty-slot case
retained a right-safe Mario position. Among noncontrol entries still in the
correct active area with Mario X≥3097 at12223, the minimum cannon3 cooldown
remained2, and slot1 remained occupied by the Goomba.

One short steering representative, `p12120-r-n1`, leaves Mario atX3098.875 at12223,
versus upper seed3098.0625. The camera is still2986, the slot1 Goomba is still
X2914 and cannon3 timer is still2. Its rightward lower flight remains12233. This
fractional player change does not free the slot or demonstrate an arrival gain.
All observed near-route paratroopa reassignments remain toslot3; no qualifying
slot0/2 reassignment was found in these earlier families.

The short horizon12280 deliberately does not measure8-3 readiness. These bounds
do not rule out a differently designed earlier route, combined inputs or later
continuation. No full-run gain is claimed.

## Evidence

- `run-summary.json` pins the three runs, generated config hashes, observer
  manifests, current scripts and baseline/no-op/R000 restore checks.
- `screening.csv` has all1,800 explicit entries with12223 state, shot timing,
  movie hashes and endpoint RAM hashes.
- `selected-checkpoints.csv` and `selected-bill-events.csv` preserve controls,
  near-route fractional changes and representative failed empty-slot cases.
- [CODE_NOTES.md](CODE_NOTES.md) records the exact assignment, timer and
  offscreen-clearance constraints from source and existing FCEUX traces.

For each completed run, invoke:

```sh
python3 experiments/E014-slot-release/observe.py --run local/experiments/E014/earlier-hops-001 --out local/experiments/E014/earlier-hops-001-observed --timeout 240
```

Repeat for `earlier-hops-002` and `earlier-steering-001` with fresh output paths.
The committed aggregate can be rebuilt from the original named run folders with
`python3 experiments/E014-slot-release/earlier/summarize.py`. Full candidate
movies, savestates and observation dumps remain ignored local artifacts.
