# E028 — Transition, camera and ending discovery

User-authorized broad discovery round after E025. Gameplay interventions are
controller inputs only, including simultaneous opposite directions. R000 remains
the 17,868-frame benchmark. Root coordinates commits and serial FCEUX replays.

## Bounds and discovery policy

At most 192 explicit initial entries across two or three distinct locations or
mechanisms. Exact additional families must be defined and committed before use.
At most 512 follow-up entries require an observed unusual or useful state and a
separate exact committed plan. Controls and repeated horizons count as entries;
read-only observations and automatic baseline restoration checks are separate.
No input trials have run at this definition stage.

Retain distinct engine, camera, collision, facing, timer and destination states,
including slower outcomes. An earlier contact alone is not a level gain. Require
the correct next playable section, and original-start calibrated FCEUX completion
before any full-run record claim. No shared tools, emulator, ROM or old evidence
are changed. Bulk output remains under ignored `local/experiments/E028/`.

## First family: 8-3 final staircase and flag contact

The prior discovery work did not vary this ending directly. R000's final jump
holds A on 14441–14472 and crosses above the visible playfield before flag
contact at 14489/Y17 with clock244. The ordinary flag slide follows. The source
skips background collisions while Y-high differs from1 (`prg.asm:11124–11132`),
normalizes facing on first flag contact (`11386–11415`), and ends the flag slide
when Mario reaches Y162 or the flag reaches Y170 (`5462–5515`). `RunGameTimer`
does not decrement during engine4/5 (`5301–5348`). Contact height, contact time,
remaining slide and ending timer therefore need joint observation.

**Hypothesis:** a different final jump phase may reveal an earlier low contact,
base contact, missed-pole state or slide behavior with a useful complete ending.
This is untested; a lower sprite or earlier contact does not establish a gain.
The 8-3 author rationale about fireworks is prior evidence, not a calibrated
exclusion of every contact/ending policy in this family.

Parent: `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after14425: normal8-3, grounded, X3255.4375/Y48, raw speed40, facing1,
camera3143. These are read-only R000 observations; the parent/frame reproduce
the full starting state and the harness restores complete savestates.

`generate_flag.py` defines exactly32 entries: one inherited noop, one no-final-
jump diagnostic, and jump starts14427/14431/14435/14439/14441/14443 crossed with
A holds1/4/8/16/32. Clear and replace only A during14426–14474. Preserve every
other controller bit, all other rows, reset and controller2. The14441/hold32
anchor equals R000, giving30 changed movies, two baseline-input entries and31
distinct movies. No Start/Select is introduced.

Horizon15300 includes the baseline's correct playable8-4 start15223. Require
world7, level3, mode1, task3, engine8, castle type3, player page0. Measure first
engine4/5, contact Y/high byte and clock, flag/slide exit, fireworks, castle task,
camera, normal return or death, and correct8-4 readiness. The earlier boundary
margin for this family is unknown. A useful altered pole state may earn a
separately bounded local repair; the inherited suffix alone is not a proof of
impossibility.

The shared harness runs the finite inputs. `observe.py`/`observe.lua` are a local
read-only adaptation of E018's fixed-input observer, adding ending/clock/parser
and whirlpool watches unavailable in the shared harness. They replay the exact
same inputs and check branch restoration and the entire repeated baseline
trace/RAM; they do not create another input family or modify gameplay memory.

After root reviews, commits and releases this family:

```sh
python3 experiments/E028-transition-discovery/generate_flag.py
python3 scripts/try_inputs.py --config experiments/E028-transition-discovery/flag-pilot.json --out local/experiments/E028/flag-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E028/flag-001 --out local/experiments/E028/flag-observed-001 --end 15300
```

Other locations remain under source/trace reconnaissance; no implicit input
family is authorized by the unused initial allowance.
