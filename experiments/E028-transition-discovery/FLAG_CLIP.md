# Push the observed low pole contact into a base clip

The initial 32-entry pilot completed with no earlier8-4. Fifteen changed
entries and the two parent-input controls tie15223, one reaches15244, and the remaining changed entries do not
reach8-4 by15300. The low `jump-14441-h01` trajectory is distinctive: it reaches
the pole at14489/Y160 with clock244, but still waits until14550 for engine5,
exactly the baseline's61-frame slide interval. This is a measured setup,
not a timing gain.

Source explains the trap: `FlagpoleSlide` stops forcing Down once Y≥158
(`prg.asm:4631–4647`), but `FlagpoleRoutine` ends the slide when Mario Y≥162
or the flag Y≥170 (`5462–5515`). At the low contact, the preceding foot check
lands Mario on the base atY160. It never reaches162 during the slide, so the
flag still governs the wait. R000's actual1-1 base clip instead contacts atY164
and reaches engine5 in that same after-frame sample1288.

This follow-up attempts the known base-clip mechanism at8-3, not a claim of a
new game-wide glitch. The one-frame earlier jump and contact-phase steering
change the first foot collision from shallow landing toward side ejection.
The familiar ejection/ground/jump sequence must be observed, not presumed.

## Exact family before execution

Parent R000 SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch14437, horizon15500. Normal8-3, full speed40 and grounded atop the final
stairs, facing1. The full original movie/frame reproduce the state; the harness
uses full savestate restoration.

49 explicit follow-up entries: one inherited no-op plus:

- Jump14438/14439/14440/14441, A hold1/2.
- Frame14486 mask neutral/Left/Left+Right.
- Nominal contact frameC14489/14490.

For each of48 tuples, reconstruct14438–14504 by first clearing only A from the
inherited masks. Replace14440 with Right-only to preserve right-facing setup,
then overlay the selected A hold. Replace14486 with the chosen complete mask.
Use neutral fromC through14504, except LR atC+1, Right atC+3, and LR+A atC+4.
Preserve all outside rows, reset and controller2. This is49 distinct movies;
there is no changed-input run before root review, commit and GO.

The local objective is actual base ejection/grounding and engine5 pole contact
atY≥162. Record accepted jump, collision timer, contact height and clock, ending
tasks and fireworks (255 is the no-fireworks sentinel, not255 explosions).
The primary target is correct playable8-4 before15223, using the same full
predicate as the first pilot. The15500 horizon covers ordinary ending costs
and three-firework continuations. If one reaches8-4 earlier, stop breadth and
repair its complete continuation; if an effect is real but late, retain it with
its measured cost. This uses49 of the conditionally allowed512 follow-up entries.

```sh
python3 experiments/E028-transition-discovery/generate_flag_clip.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/flag-clip.json --out local/experiments/E028/flag-clip-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/flag-clip-001 --out local/experiments/E028/flag-clip-observed-001 --end 15500
```
