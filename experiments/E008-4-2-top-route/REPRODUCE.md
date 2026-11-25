# Reproduce E008

Run from the repository root with the pinned local tools and ROM. Commands below
use the original ignored output paths so the next stages' input references match.
On a machine with those paths already present, use a separate checkout or retain
all inputs and choose fresh output paths; the harness refuses to overwrite runs.
Original compact hashes/outcomes are in [screening.json](screening.json).

Download the source input archive from the URL in [source.json](source.json),
verify its SHA-256, and extract `SuperMarioBros-LightSpike.fm2` into
`local/experiments/E008/reference/`. This is a TAS input movie, not a ROM.

```sh
python3 experiments/E008-4-2-top-route/generate.py --out local/experiments/E008/transplant.json
python3 scripts/try_inputs.py --config local/experiments/E008/transplant.json --out local/experiments/E008/transplant-001 --timeout 120

python3 experiments/E008-4-2-top-route/sweep.py --arm pipe --out local/experiments/E008/pipe.json
python3 scripts/try_inputs.py --movie local/experiments/E008/transplant-001/candidates/transplantmshiftp0.fm2 --config local/experiments/E008/pipe.json --out local/experiments/E008/pipe-001 --timeout 120

python3 experiments/E008-4-2-top-route/sweep.py --arm retime --out local/experiments/E008/retime.json
python3 scripts/try_inputs.py --movie local/experiments/E008/transplant-001/candidates/transplantmshiftp0.fm2 --config local/experiments/E008/retime.json --out local/experiments/E008/retime-001 --timeout 120
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/retime.json --out local/experiments/E008/retime-best-001 --timeout 120

python3 experiments/E008-4-2-top-route/clip_sweep.py --withhold-resume-right --out local/experiments/E008/clip-configs
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/clip-configs/clip-1.json --out local/experiments/E008/clip-001 --timeout 120
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/clip-configs/clip-2.json --out local/experiments/E008/clip-002 --timeout 120

python3 experiments/E008-4-2-top-route/clip_sweep.py --out local/experiments/E008/clip-configs-corrected
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/clip-configs-corrected/clip-1.json --out local/experiments/E008/clip-003 --timeout 120
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/clip-configs-corrected/clip-2.json --out local/experiments/E008/clip-004 --timeout 120

python3 experiments/E008-4-2-top-route/continue_clip.py --out local/experiments/E008/continue-clip.json
python3 scripts/try_inputs.py --movie local/experiments/E008/pipe-001/candidates/b7154-lr7159-d7165-n0.fm2 --config local/experiments/E008/continue-clip.json --out local/experiments/E008/continue-clip-001 --timeout 120
python3 scripts/try_inputs.py --movie local/experiments/E008/clip-003/candidates/j6774-h11-b8-t6791-e6799.fm2 --config local/experiments/E008/pipe.json --out local/experiments/E008/pipe-fast-clip-001 --timeout 120
```

For a read-only native trace of the selected local gain, using a fresh output:

```sh
python3 experiments/E008-4-2-top-route/inspect.py --movie experiments/E008-4-2-top-route/candidates/top-route-seven-frame-local.fm2 --out local/experiments/E008/selected-trace-repeat
```

Full FCEUX verification uses the unchanged timing tool and a fresh output:

```sh
python3 scripts/measure_timing.py --movie experiments/E008-4-2-top-route/candidates/top-route-seven-frame-local.fm2 --out local/experiments/E008/fceux-partial-repeat --limit 19000
```

See `scripts/measure_timing.py --help` and [TIMING.md](../../docs/TIMING.md) for
its supported options and finish convention. Expected selected-movie hash is
`aed5180ce71abff6821f486e744a179df40cc44e9b6365571597132d685e81ef`.
