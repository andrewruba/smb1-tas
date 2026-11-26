# Conditional low-flag fraction audit

This source calculation finds no larger useful flag fraction within the original
Y/contact schedule. All64 force phases and all horizontal input sequences over
1282–1288 reach at most **fraction.4375 with moving1**. That is E047's measured
maximum: the resulting1413 castle position3266.75 remains.25px short. Losing
a small amount of X upstream does not improve this bound by wrapping the
fractional byte; a loss of half a pixel already prevents the required shaft grab.

This is independently reviewed arithmetic, **not additional emulator coverage**.
The five explicit E047 pilot entries remain its only gameplay family: four
changed histories and a no-op, plus the automatic baseline. Changed jump timing,
grounded waits and other contact heights are
outside the result.

## Exact domain and reachable versus granted state

The calculation starts after1281 with the observed R000 state:
X3155.9375/Y161, state1, raw/cache40, facing1/moving1, collision255 and
RunningSpeed40. It varies two axes:

- Force takes each residue0,4,...,252. Each is source-reachable at unchanged
  capped movement by adding Right while preserving the other original bits.
  The verified horizontally neutral, airborne windows1214–1230 have facing2
  and friction456;1234–1280 have facing1 and friction228. Choosing k=0..17 and
  n=0..47 updates gives `F=(80−56k−28n) mod256`, covering all64 residues.
  Existing A holds in the first window are preserved. These preparations were
  not run as64 emulator histories.
- Initial X loses0..15 sixteenths. **Every joint nonzero-loss/force tuple is
  granted**, not claimed controller-reconstructed. This enlarges the model's
  initial domain for a conditional bound; it cannot certify a reachable candidate.

For each of1,024 start tuples, the domain contains every neutral/Right/Left/LR
sequence on1282–1288:16,384 sequences per start, or16,777,216 Cartesian sequences
before pruning. A is fixed to a fresh press on1286 only. The retained after-frame
Y schedule is165,169,173,176,172,168,164, with floor grounding1285 and the
low jump1286. A changed landing, missing ground, head bump, earlier grab or
jump cache>=25 leaves this domain and is rejected, not classified as unplayable.

## Source model and input-order constraints

The [small model](source-phase/model.py) implements horizontal physics and cache
updates, nonzero-speed moving-direction updates, collision filtering, ordered
head/feet/side checks, directional ejection and pole integer placement. It uses
the measured E025 visit4 terrain: column198/X3168–3183 contains shaft$25 at
Y48–191 and base$61 atY192–207; the surrounding floor is atY208. Small-player
probes are head(+8,+18), feet(+3/+12,+32) and sides(+2/+13,+24).

Relevant verified `prg.asm` sections are controller filtering4357–4419,
movement dispatch4702–4800, physics/friction4886–5141, player background
collision11108–11456, `ImpedePlayerMove`11547–11587 and probe coordinates/
returned nibble12300–12360. In particular:

- `PutPlayerOnVine` preserves positional fraction but only runs if the side
  probe's returned **player X nibble** is6..9. On this left approach that means
  integerX3158..3161 before placement. A fractional wrap cannot bypass this gate.
- Every retained movement update is airborne before dispatch. On1286, fresh A
  sets state1 before `X_Physics`; consequently neither grounded match+B
  acceleration nor `GetPlayerAnimSpeed`/`ProcSkid` runs. B variants therefore
  add no distinct horizontal behavior in this schedule.
- Grounded Down+LR on1286 clears LR and UD before the fresh jump, preserving A.
  It becomes the modeled neutral+A case, with no later skid call. Down without
  LR likewise adds no horizontal effect; small Mario does not crouch. Other
  updates start airborne, and the local floor/flag cannot satisfy a pipe-entry
  tile pair. Up/Down variants therefore collapse to existing cases here. This
  does not cover changed A edges, waits, pause/Select or another state path.

Vertical integration, enemies, camera/parser updates and later ending code are
not simulated. The vertical schedule is an explicit conditioning requirement.
Equivalent **modeled** states merge by X, raw speed, force, cached speed, moving
direction, collision bits and state; this is not full-emulator-state merging.

## Validation and enumeration

Before enumeration, the model reproduces all seven updates1282–1288 for
baseline, grab-right, phase-six and phase-six-grab-right: **280 values over28
frames**, ten values per frame (X in sixteenths, signed raw speed, force, cache,
moving, collision, state, facing, RunningSpeed and Y). The histories come from
E047's existing native pilot. A separate agent reviewed the source ordering and
reran this comparison and enumeration before the audit was preserved.

The deduplicated calculation expands **150,134 modeled states**, evaluates
**600,536 mask transitions**, and accepts **302,561 transitions** before
merging equal successors. These are arithmetic counts, not gameplay trials.
Per-frame counts, per-loss frontier sizes, maxima and one best witness are in
the [compact results](source-phase/results.json).

| Granted upstream X loss | Maximum moving1 grab fraction |
| --- | ---: |
| 0 | .4375 |
| 1/16 | .375 |
| 2/16 | .3125 |
| 3/16 | .25 |
| 4/16 | .1875 |
| 5/16 | .125 |
| 6/16 | .0625 |
| 7/16 | 0 |
| 8/16 through15/16 | No grab in this schedule |

At zero loss, an arithmetic maximum witness uses force116 and
neutral/Left/neutral/Right/Left+A/neutral/Right on1282–1288. It reaches the same
maximum as E047's measured force168/LR variant; it is not a better trial
candidate. The maximum pre-placement X is3158.4375. Subtracting half a pixel
would wrap its fraction to.9375 but leave integerX3157, outside the shaft gate.

## Reproduction and hashes

From the repository root, this command checks the pinned sources, validates the
existing traces, reruns the arithmetic and compares the compact results without
launching an emulator or writing files:

```sh
python3 experiments/E047-flag-moving-direction/source-phase/model.py
```

`--write` regenerates only `source-phase/results.json`. Large original traces
remain ignored local evidence and are required to reproduce the comparison.
The script and results preserve eight exact source/evidence hashes, including:

| Source | SHA-256 |
| --- | --- |
| Verified `prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| Verified `smb1.lst` | `7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3` |
| E025 parsed columns | `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477` |
| E047 native trace | `3739690499ffdfdc513bd529de413a60f6be39a1b70c7c645f4f0383eba5db75` |
| E047 native run manifest | `0a844b4606c134de4f6036f8e022650df38e843a191baafa1d09a15f338fdfac` |

The results also hash the arithmetic script itself. This bounded closure does
not establish global flag-route optimality or replace original-start replay.
