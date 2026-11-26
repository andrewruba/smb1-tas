# E019 underwater direction repair

**Native pilot complete: the pipe failure is recoverable.** Four Right frames
after the early branch restore entry; one Right changes facing but stops short
of contact. The source-backed plan was committed at `591a4e1`, following the
E019 arm plan at `9e52fa1`. **12 of the arm's 512 permitted explicit entries**
were used, including two explicit no-ops. No full-run improvement is claimed.
The shared harness and observer are unchanged. The native results below are
now supplemented by three original-start pinned FCEUX replays; see the
[verification catalog](../verification/evidence/summary.json).

## Independent FCEUX verification

The early four-Right movie enters the side pipe at17434 and reaches correct
final-room control at17608. The late eight-Right movie enters at17595 and reaches
the room at17769. The early one-Right control normalizes facing to1 but stops at
X1074.625 and does not enter by18000. These reproduce the native observations.
Read-only instruction snapshots at the side-pipe check and after-frame fields
are retained in the verification catalog. No full-run finish is claimed.

## Observed recovery and its bounds

| Consumed parent rows | Right hold | First side-pipe engine2 | Final-room control ready |
| --- | --- | --- | --- |
| 17430 | 1 | No match by18000 | No match by18000 |
| 17430 | 2 | Not separately traced | No match by18000 |
| 17430 | 4 | 17434 | 17608 |
| 17430 | 8 or 16 | Not separately traced | 17608 |
| 17589 | 1 or 2 | Not separately traced | No match by18000 |
| 17589 | 4 | 17596 | 17770 |
| 17589 | 8 | 17595 | 17769 |
| 17589 | 16 | Not separately traced | 17769 |
| Either | Inherited no-op | No match in parent trace | No match by18000 |

The early four-frame result reaches the final room 19 frames after R000's
previously measured17589 endpoint. It repairs E012's failed route; it is not a
speedup. All successful candidates use a deliberately neutral continuation and
make no full-run completion claim.

The five original-start native re-observations confirm:

- **Early one Right:** facing3 becomes1 at17431, but Mario stops at
  X1074.625, Y112 with raw speed0 and force152. This persists through18000;
  the side probe never reaches column1088. This confirms the source prediction
  for a neutral continuation independently of E012's inherited suffix.
- **Early four Right:** entry occurs at17434, X1075.0625, Y112, facing1,
  state0, followed by final-room control at17608.
- **Late four Right:** after release, residual motion still reaches
  X1075.0 and entry at17596. Eight Right frames reach X1075.1875 and entry
  one frame earlier, at17595. Both retain Y112 until entry.
- **Unchanged parent:** first roof landing remains17629, X1077.6875, Y80,
  facing1. At17848 and18000 it is X1089.8125, Y80, facing2/moving2,
  speed0, force0 and side timer0. The persistent late state is not facing3.

[Screening](evidence/screening.csv) retains all 12 explicit entries and the two
automatic direct baselines. [Checkpoints](evidence/checkpoints.csv) retain the
decisive native states. [Run summary](evidence/run-summary.json) preserves hashes,
the exact configs, output paths and five observer manifests. There are 10
modified entries and two explicit inherited no-ops, **11 distinct movie hashes**;
the two direct baseline evaluations and two automatic restoration repeats are
separate. Both restoration checks and both explicit no-op comparisons passed.
Five selected read-only replays are re-observations, not new trial entries.

The retained movies are [early one Right](candidates/early-one.fm2),
[early four Right](candidates/early-four.fm2),
[late four Right](candidates/late-four.fm2), and
[late eight Right](candidates/late-eight.fm2). The original parent remains in
E012. These bounded results establish ordinary recovery at two starting states;
they do not test every hold duration, optimize entry, or prove a novel glitch.
No collision instruction hooks were used by this native arm.

## Source diagnosis and retained evidence

Parent: E012's `candidates/lr-stuck.fm2`, SHA-256
`e9d7b9b640b96354f4b6decbd4cb7c9cf7451a6d8f9bddf955295ee87bfd4fbe`,
17,868 input rows. Preserve this artifact and the R000 baseline unchanged.

`ChkPBtm` requires player state zero, facing exactly 1, and metatile `$6c`
or `$1f` before entering the side pipe (`prg.asm:11287-11325`). The E012 LR
perturbation retains facing 3 at its first collision, rejecting entry. Its
existing trace has X1074.375, Y112 after frame17430 and again after17589.

The later stationary Y80 state has a different explanation. WaterArea3's
page4 object `$45,$09` places the one-column water pipe at X1088-1103. Its top
`$6b` occupies Y112-127 and bottom `$6c` Y128-143 (`levels/objects.asm:504-509`,
`WaterPipe`, `prg.asm:3340-3348`). For small Mario, feet sample X+3/X+12 and
Y+32; sides sample X+2/X+13 and Y+24 (`prg.asm:12295-12308`). At Y80 the feet
therefore sample the pipe roof, while the sides sample tile row96 rather than
the entry tile. `LandPlyr` aligns Y and clears vertical speed/force
(`prg.asm:11221-11235`).

E012's existing native trace first records this roof landing at17629,
X1077.6875, Y80, facing1. Later A pulses briefly bump the ceiling and land
again. By17848 the retained trace has X1089.8125, Y80, facing2/moving2, zero
horizontal speed/force and side timer0; its neutral tail starts17850. Thus the
final persistence is ordinary support above the pipe after a missed entry,
not evidence that facing3 remained locked or that Mario entered its interior.
The new parent replay corroborates these after-frame observations; they are
not collision instruction-hook verification.

E012's one-Right recovery can fail simply because it does not reach the pipe.
At17430, raw speed1 and force48 precede the pulse. Source prediction: Right
sets facing1 and gives X1074.5; subsequent neutral deceleration stops near
X1074.625. The right probe remains at integer X+13=1087, short of column1088.
Longer Right with Y112 preserved is the untested repair mechanism. The inherited
A at17591 instead changes height and leads toward the roof.

## Exact pilot bounds

| Consumed parent rows / branch | First edited row | Right holds | Explicit control |
| --- | --- | --- | --- |
| 17430 | 17431 | 1, 2, 4, 8, 16 frames | Original inherited suffix |
| 17589 | 17590 | 1, 2, 4, 8, 16 frames | Original inherited suffix |

Each intervention holds only Right, then neutral input through18000. Edits end
at the actual EOF, row17868; the unchanged harness naturally supplies neutral
input after EOF. The generator never edits or extends the parent and preserves
controller2 and command bytes. No-op edits are empty and retain the inherited
suffix, including its later A inputs. Consequently each batch has six explicit
entries; the harness's own baseline/restoration checks are additional automatic
controls, reported separately. This is a repair diagnostic, not a search for
the fastest full-run suffix.

Pre-run predictions, retained here for comparison: facing becomes1 on the first Right
frame, Y112 remains stable until entry, and sufficiently long holds advance
integer X to at least1075 so the side probe reaches the pipe. The early
four-frame hold and late eight-frame hold should be sufficient. A single Right
may normalize facing without causing entry. Any contradicted prediction must
be recorded rather than treated as a harness failure.

Primary endpoint: first correct final-room control state through18000:
world7, level3, mode1, task3, engine8, area type3, player page16. This follows
E012's destination control. Secondary observations: first engine2 entry,
X/subpixel, speed/force, Y/vertical speed, facing/moving direction, grounded
state, side timer, camera and loaded destination. At an instruction hook,
inspect the sampled metatile and state/facing at `ChkPBtm`; end-of-frame scratch
RAM is not a substitute. A recovered room transition would demonstrate ordinary
recovery from the altered state, not a faster run or a new discovery.

## Generate, then run after the plan commit

From the repository root, generate both explicit configs:

```sh
python3 experiments/E019-code-inconsistencies/underwater/generate.py --branch 17430 --out local/experiments/E019/underwater-17430.json
python3 experiments/E019-code-inconsistencies/underwater/generate.py --branch 17589 --out local/experiments/E019/underwater-17589.json
```

Use the fixed E012 movie explicitly; the harness default is R000:

```sh
python3 scripts/try_inputs.py --config local/experiments/E019/underwater-17430.json --movie experiments/E012-weird-code-effects/candidates/lr-stuck.fm2 --out local/experiments/E019/underwater-17430-001 --timeout 120
python3 scripts/try_inputs.py --config local/experiments/E019/underwater-17589.json --movie experiments/E012-weird-code-effects/candidates/lr-stuck.fm2 --out local/experiments/E019/underwater-17589-001 --timeout 120
```

All output paths must be fresh. Retain compact results, hashes and selected
movies here after observation; full trial exports and traces stay local.
Select the shortest successful hold in each batch, the early one-frame failure
if reproduced, and the original parent for read-only comparison. Reuse
`experiments/E010-cannon-history/probe.py` with the selected `--movie`,
`--start 17400 --end 18000`, and fresh
`local/experiments/E019/underwater-trace-*` outputs. This observer supplies
facing/moving fields and first engine2 but does not hook collision instructions.
Count these re-observations separately from the 12 distinct configured entries.
Pinned original-start FCEUX replay and any instruction hooks are coordinated by
the root agent; no FCEUX work runs concurrently from this arm.

After the two batches and five named observer outputs exist, `summarize.py`
copies the four selected movies and writes the compact native catalog. It
refuses to replace existing artifacts; the committed evidence already contains
the output of its first invocation. It does not run an emulator.

## Untested future lead: fireball direction indexing

Apart from the known vine indexing, `FireballObjCore` directly indexes a
two-entry table with facing after `DEY` (`prg.asm:5217-5220`). The existing
byte-identical assembler listing gives these exact addresses and bytes:

| Facing | Y after DEY | Read address | Byte | Signed horizontal speed |
| --- | --- | --- | --- | --- |
| 1 | 0 | `$b687` | `$40` | +4 pixels/frame |
| 2 | 1 | `$b688` | `$c0` | -4 pixels/frame |
| 3 | 2 | `$b689` | `$86`, the following STX opcode | -7.625 pixels/frame |
| 0 | 255 | `$b786` | `$a9`, the ResGTCtrl LDA opcode | -5.4375 pixels/frame |

`LDY PlayerFacingDir` is at`$b6ab`, `DEY` at`$b6ad`, the table read at`$b6ae`,
and fireball speed store at`$b6b1`. Facing0 wraps the register to255; unlike
the vine's `table-1,Y` expression, this does not read the preceding byte.
Fireball vertical speed is initialized separately to4 at`$b6b3`; this table
does not alter player vertical speed.

Throwing requires Fire Mario (`PlayerStatus >= 2`), a fresh B edge, an inactive
selected fireball slot, player Y high byte1, no crouching, and player state
other than climbing3 (`prg.asm:5142-5171`). Movement/collision runs before
fireball processing (`prg.asm:4084-4091`), so grounded/swimming LR+B could
install facing3 and throw in the same frame when those gates hold. Facing0
would have to survive leaving the vine before throwing. No flower acquisition,
fireball experiment or controller-reachability claim for that full setup is
part of this 12-entry pilot. No direct facing-indexed player vertical-physics
table was found; indirect speed/contact effects remain possible.
