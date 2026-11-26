# Tied-entry continuation-state audit

This offline audit compares retained E045–E047 observations, with the denser
E044 recovery traces used to locate convergence. It creates no controller
histories and runs no emulator. The offline index validates each V2 run manifest,
hashed CSVs and exported movie provenance before comparison.

## Findings

| Family | Correct section event | Complete recorded RAM at the event | Later evidence |
| --- | --- | --- | --- |
| E045 five successful recovery children | 8-4 room control at 16354 | All 2,048 bytes equal R000 | Equal at 16420; dense E044 evidence establishes equality on every frame 16234–16420 |
| E046 changed early-stomp histories | Neither reaches the correct room | No tied continuation | Baseline/noop reproduce the same 16354 RAM as E045 |
| E047 three changed ordinary ties | 1-2 control at 2486 | All 2,048 bytes equal R000 | Equal again at 2600 |

The E045 children are `hold-5--recovery--jump-16090-h6`, `-h8`, `-h10`,
`-h12` and `-h16`. Their section RAM SHA256 is
`0eed690b17779929595a8cc19b56cb9209f6ff82da7cc1979387c5f3daf580c4`.
Each still differs from R000 in 81 bytes at pipe entry 16184. The corresponding
old E044 `jump-16090-h*` traces contain 335 common samples on 16086–16420:
the final difference is at 16233, followed by 187 consecutive equal snapshots.
The eight remaining differing addresses at 16233 are `$00a0`, `$00a1`, `$00cf`,
`$00d3`, `$0117`, `$0118`, `$011e` and `$011f`. Thus checking only the player
tuple would have missed genuine intermediate diversity, but none survives the
observed room transition.

The E047 ordinary ties are `grab-right`, `phase-six` and
`phase-six-grab-right`. Their section RAM SHA256 is
`aadae0107006e8e63f1faf5c9471e4681e0dee1955d5afb9af2228dcfb32994a`.
`phase-six` already matches at flag contact 1288 and every later stored common
frame. The two Right-grab histories still differ at sampled frame 1818, then
match at 2486. No dense trace covers that interval, so the exact convergence
frame is unknown. Across all common stored frames, these three histories have
the same RNG bytes `$07a7–$07ad` and clock digits/timer `$07f8–$07fa`/`$0787`
as baseline. Other timers, camera, position and animation bytes can differ
before the transition.

E047 `early-phase-four-grab-right` reaches control at 2507, 21 frames late.
Comparing its control event with baseline's 2486 event yields nine differences:
seven RNG bytes, saved input and `$074a`. These are differently timed events,
not a surviving advantage at a tied arrival. At common frame 2600 it differs
in 327 RAM bytes.

**RAM equality is not full-machine equivalence.** These comparisons do not
compare CPU registers, PPU/APU state, mapper state or complete serialized
savestates. They justify no RAM-equivalence pruning rule. They do show that the
recorded RAM supplies no overlooked continuation advantage for these tied
entries.

## E042 archive lead and completed follow-up

The subsequent [E048 observation](../experiments/E048-tied-entry-phase/RESULTS.md)
resolves the collision-phase question described below. Original-start FCEUX
shows initialization clearing `$0009` nine frames earlier in the failed splice,
followed by tied control at 7933 but opposite collision parity. Executed hooks
confirm the Buzzy Beetle stomp at 8026 instead of 8027. RNG and interval agree;
horizontal progress remains equal and the 22 measured player/camera fields
reconverge at 8043. Full RAM remains different. This illustrates why the index
now exposes the internal counter and all seven RNG bytes separately.

The following archive description records the evidence available before E048.

E042's tied 8-1 arrival at 7933 is a useful next offline query. Its
[first suffix repair](../experiments/E042-top-clip-force-phase/finish/README.md)
matches R000's logged movement through 8026, then differs in Y on 8027. The
[local suffix repair](../experiments/E042-top-clip-force-phase/finish2/README.md)
instead completes at the calibrated 17868-frame endpoint. Their final warp
entries differ, 7714 versus 7723, despite tied control at 7933. This is an
observed downstream distinction, with an unresolved cause.

The next query should compare the existing full terminal snapshots at 8000 in
`local/experiments/E042/pipe-k2-observed-001/terminal.csv` across histories that
tied at 7933, and inventory a same-frame E017/R000 full-RAM comparator. The
terminal snapshots are not snapshots of the earlier target event. The retained
FCEUX finish traces contain selected fields, not complete RAM or enemy state;
they cannot establish an enemy or RNG explanation by themselves. No new replay
is authorized by this audit.

## Evidence identity

All `local/` paths below are ignored, local-only evidence. Run manifests pin the
underlying CSVs and candidate movies; the direct CSV hashes make this comparison
reconstructible without changing a completed run.

| Path | SHA256 |
| --- | --- |
| `scripts/index_contact_states.py` | `5a45b9b10150a0910ca30bcabbed1a0068783573b9fb84546cd35552edbc0d7f` |
| `local/experiments/E045/regression-001/run.json` | `e33795a784b195478b81867d51808c6ddea1fb9dc0d258dda3b6ea6402d37f96` |
| `local/experiments/E045/regression-001/milestones.csv` | `930c0f822a64b21cec0c77cac96bccecb1bebd5340c4bdbfe73d6f0afb8eb8e6` |
| `local/experiments/E046/pilot-001/run.json` | `360afdc8add642ad3c16d4c352593232b7ce33513b92b23f1ad4d8e035526717` |
| `local/experiments/E046/pilot-001/milestones.csv` | `9df1afb12915be477e7171f5b7740a766e3b784c9f98a3f7a69721e8f1d9cd78` |
| `local/experiments/E047/pilot-001/run.json` | `0a844b4606c134de4f6036f8e022650df38e843a191baafa1d09a15f338fdfac` |
| `local/experiments/E047/pilot-001/milestones.csv` | `a8f6df9ff5f6bc73ea2d86d913a998fa970357379f9f99e3937d8310fb966dda` |
| `local/experiments/E047/pilot-001/trace.csv` | `3739690499ffdfdc513bd529de413a60f6be39a1b70c7c645f4f0383eba5db75` |
| `local/experiments/E044/observed-001/geometry-ram.csv` | `47a62926b6b91462d2e2a8b57b1e6ec7b3e345660f37e8485371fcc67bc02554` |
| `local/experiments/E044/recovery-observed-001/geometry-ram.csv` | `c0eb0eb81c09d16754c6873ae59029e303a2dca5f2cff72b90666be37ef47742` |
