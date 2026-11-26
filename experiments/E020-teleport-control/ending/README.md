# E020 — Ending triggers and flagpole direction controls

**Native bounded test complete: no new teleport or earlier ending event.**
The two batches contain 386 explicit entries and 379 distinct movie hashes.
Both automatic baseline/restoration checks and explicit no-op checks passed.
All 370 entries that entered an ending routine did so on the baseline event
frame with facing1. The other 16 entries missed the 1-1 ending within the
100-frame horizon. No next-level or full-run time saving is claimed.

## Observed results and limits

| Window | Explicit entries | Enter ending routine | First ending frame | Facing at that event |
| --- | ---: | ---: | ---: | --- |
| 1-1 | 193 | 177 | 1288, engine5 | 1 in all177 |
| 8-3 | 193 | 193 | 14489, engine4 | 1 in all193 |

No after-frame sample in either family has facing0 or3. This supports the
predicted direction constraints for these windows; it does not by itself prove
which assignment ran inside the collision routine. Many input bits are ignored
once the ending routine takes over. A pulse identical to inherited input is
still counted as a configured entry, which is why distinct movie counts differ.

The retained [1-1 LR ending input](candidates/one-LR-contact.fm2) presses LR on1288.
Its raw saved pad is3 at the event, but after-frame facing is1 and engine5.
The [8-3 LR contact](candidates/eight-LR-contact.fm2) presses LR on14489:
the preceding sample has facing2/engine8, then contact has raw pad3,
facing1/engine4. These are useful selections for root's independent read-only
FCEUX collision hooks. No FCEUX replay is included in this native arm's catalog.

[Native evidence](evidence/native-summary.json) retains both original manifests,
exact configs, hashes, control results and selected movie provenance.
[Results](results.csv) contains all386 explicit entries and the two automatic
direct baselines; [checkpoints](evidence/checkpoints.csv) show the selected
contacts and baseline transitions. Full traces and all trial movies remain
ignored under local/experiments/E020/ending-{one,eight}-001. The summarizer
refuses to replace existing retained evidence. No shared tools were changed.

## Original source audit and pre-trial plan

This arm asks whether the vine's transient coordinate rewrite can itself reach
an ending condition, and whether a flagpole provides another input-reachable
route to the same invalid-facing placement. Code facts below use the pinned,
byte-identical disassembly in `external/smb1-disassembly/src/prg.asm`.
No source hypothesis is a replay result.

## Source facts before trials

The normal player update calls `ScrollHandler`, computes player bounding boxes,
then calls `PlayerBGCollision` (4411–4415). Background collision checks feet
before sides. A non-rising foot collision with metatile `$c5` jumps to
`HandleAxeMetatile` (11202–11209), which changes operation mode to victory
(11344–11350). The side-climbing path instead uses `JMP HandleClimbing`
(11273–11278); the placement routine's RTS exits the entire background-collision
call (11427–11457). There is no second player-background collision call later
in the ordinary game engine. Thus a vine placement does not immediately retest
its new X against an axe or flag in the same frame.

The flagpole uses metatiles `$24/$25`. Initial contact explicitly sets facing1
before entering the placement routine (11380–11416). The exception at11387–11389
skips that assignment only when engine5 is already running. However engine5's
`PlayerEndLevel` forces Right through `AutoControlPlayer` (4654–4656); raw user
Left+Right does not reach normal directional processing during this routine.
Ground movement copies the forced Right into facing1 (4735–4740); climbing
side-switching can store2 via `1 XOR 3` (4846–4848). This exception by itself
does not establish a controller route to facing0 or3 on the pole.

Ordinary next-level progression waits for `StarFlagTaskControl == 5`, then
increments level/area (4677–4693). Castle victory walking tests an exact player
page/X threshold (525–530), but only after victory mode has already started,
and still calls `AutoControlPlayer` (536). Enemy destination parsing uses the
camera's right boundary (6879–6886); castle loop commands use `CurrentPageLoc`
(6804–6806). A huge player X alone is not any of these ending predicates.

Enemy processing follows player collision (4084–4095). A low vine contact
that leaves engine8 can theoretically overlap a local enemy/powerup using the
bounding box computed before the position rewrite. Injury or powerups can
change the next routine and temporarily freeze updates (10411–10453,
10587–10618). A high contact sets engine1, while ordinary enemy collision
requires engine8 (10476–10478). No reachable overlap setup or useful ending
effect from this possibility is established here; it is not part of this grid.

## Exact finite plan, before execution

Parent: immutable R000 original-start movie
`movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
All unchanged rows, reset command
and controller2 bytes are preserved. Branch states are restored using complete
emulator savestates, not reconstructed from selected RAM fields.

E006's existing calibrated after-frame phases put first1-1 engine5 at1288.
The ordinary8-3 ending enters engine4 at14489 and engine5 at14550. These are
reference states, not proof that every changed input touches the pole there.

| Family | Consumed parent rows | One-frame pulse rows | Horizon | Explicit entries |
| --- | ---: | --- | ---: | ---: |
| `one` | 1286 | 1287,1288,1289 | 1386 | 193 |
| `eight` | 14487 | 14488,14489,14490 | 14587 | 193 |

At each of the three pulse rows, enumerate all64 combinations of R/L/D/U/B/A,
with Start and Select released. The edit replaces exactly that one full
controller1 mask; the original suffix resumes immediately afterward. Opposite
directions remain intact. Add one explicit inherited no-op per family:
192 mask/time entries plus one noop,386 total within this arm's512-entry bound.
Duplicate movie hashes, including a pulse identical to its inherited input,
remain configured entries and are reported separately from distinct movies.

Use the E020 experiment-local native worker to observe after-frame engine,
facing/state, player/camera coordinates and loading state. Each invocation has
an additional automatic direct baseline and restored baseline. Its generic
`first_large_page` diagnostic (page>8) is **not** a teleport metric for these
levels; compare actual coordinates/state with the baseline and inspect source
predicates. The horizon covers the initial end sequence, not next-level arrival.
No local/next-level/full-run saving is scored by this arm.

If variants reach the pole, compare their facing and placement with controls.
After-frame facing alone cannot prove normalization occurred inside a routine;
root will independently replay selected contacts in FCEUX using read-only
hooks at `FlagpoleCollision` `$de41` and `PutPlayerOnVine` `$de88`/exit `$debc`.
Any earlier contact or unusual position needs a correct-next-level continuation
before being called a gain. No RAM/ROM writes or shared-tool modifications.

After root commits this plan, generate and run with fresh output names:

```sh
python3 experiments/E020-teleport-control/ending/generate.py one --out local/experiments/E020/ending-one.json
python3 experiments/E020-teleport-control/native/run.py --config local/experiments/E020/ending-one.json --out local/experiments/E020/ending-one-001
python3 experiments/E020-teleport-control/ending/generate.py eight --out local/experiments/E020/ending-eight.json
python3 experiments/E020-teleport-control/native/run.py --config local/experiments/E020/ending-eight.json --out local/experiments/E020/ending-eight-001
```

No trials had run when this plan was written. Broad controller reachability,
other pole setups, alternate ROMs and every possible glitch combination are
outside this finite test. A negative result will bound these two contact windows,
not prove global impossibility.
