# E031 — Position and camera updates outside ordinary movement

## Pretrial scope

User-authorized discovery arm alongside E030 underwater acceleration. All
gameplay interventions are controller inputs, including opposing directions.
Root owns commits, generated history and serialized original-start FCEUX runs.
No ROM, RAM or register writes; no shared tool changes. R000 remains the
17,868-frame benchmark. This file defines a finite first gate, not a result.

Initial ceiling128 explicit entries; conditional ceiling256 only after an
observed useful state and a separately defined, committed continuation. Controls,
repeated histories and changed horizons count. Read-only observations are
separate. No input family runs before root review, commit and GO.

Required workflow/progress/frame-rule/trick/toolchain/game-code/acceleration and
E006 hypothesis references were read, together with completed E019–E029 bounds.
The source audit is recorded in [SOURCE_AUDIT.md](SOURCE_AUDIT.md).

## First lead: jumpspring camera movement while X movement is stopped

Verified source facts (`external/smb1-disassembly/src/prg.asm`):

- `MovePlayerHorizontally`6487–6537 loads `JumpspringAnimCtrl` and returns early
  when nonzero, leaving that value in A rather than an actual displacement.
- Ground/air callers4742–4743 and4788–4789 save returned A as `Player_X_Scroll`.
- `ScrollHandler`4165–4213 uses that byte, subject to scroll lock, collision
  timer and screen-position thresholds. It does not derive movement from worldX.
- Jumpspring handling5519–5568 moves playerY and changes the compression phase,
  then releases the player with force−7 or−12. A fresh A edge after the initial
  compression can choose the stronger launch. Exact timing is untested here.

Therefore a real spring contact may advance the camera while Mario's worldX
is frozen. This is not sustained arbitrary scrolling: the screen-position
threshold80 can stop it. It could alter loading/camera state, but its waiting
cost may make it useless for the run. No Mario speed gain is assumed.

Existing original-start E025 R000 observation locates a spring in8-2 at
worldX704/Y176, slot2, active11166–11335. R000 jumps over it without compressing
it; enemyY stays176. At11266, MarioX715.5625/Y143; one frame later his left foot
has passed the spring column. A slightly earlier/shorter first jump can change
the descending foot overlap. This gives concrete geometry instead of a generic
sprite-crowding or cannon-history proposal.

Evidence already on disk:
`local/experiments/E025/fresh-r000-001/trace.csv` and its `validation.json`.
The first family's observer adds the currently missing spring control/timer,
saved scroll, render-relativeX and full-RAM checkpoints. It runs only after the
same controller inputs complete in the standard bounded harness.

## Exact44-entry initial family

Parent `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch11245; horizon13250. The branch is original8-2 normal play, grounded at
X663.0625/Y176, speed40, camera551. It precedes the11250 baseline spring-clearing
jump. Preserve all reset, controller2, non-A bits and rows outside11246–11265.

One inherited no-op, one no-jump control, and42 variants: jump starts11247–11253
inclusive × A holds1–6frames. Clear A11246–11265, then insert only that A hold.
The11250/hold4 case reproduces the parent and is still counted. `generate.py`
pins the44-entry config and complete candidate hashes before emulation. The
unchanged shared harness supplies exact FM2 export and full-state restoration.

The horizon includes the complete8-2 ending. Target correct8-3 readiness is
world7,level2,mode1,task3,engine8,area type1,page0; R000 is13122. First score actual
spring activation, stationary-X camera change, launch, landing and survival.
Then score first correct8-3 readiness, not spring contact or camera alone.

The local observer replays these exact completed inputs/horizons without adding
trials. It logs common state every frame; fullRAM through11420 and at terminal
13250; baseline after full restore must reproduce the complete watched sequence
and terminalRAM. This is diagnostic observation, not a replacement for an emulator
savestate or independent FCEUX verification.

If contact is absent, close this geometry gate. If stationary-X camera movement
is demonstrated, independently replay one representative before claiming it.
Only an earlier section or a concrete affordable loader/contact payoff earns
a finite continuation. A costly new visual effect does not automatically justify
another Bill search. Useful new states remain available even if slower. Any
earlier correct section is pursued to the calibrated finish and original-start
FCEUX verification before promotion.

Bulk files remain under ignored `local/experiments/E031/`. Selected movies,
compact evidence and bounded negative results belong here. No trial has run yet.

After root commit and GO:

```sh
python3 experiments/E031-position-camera-discovery/generate.py
python3 scripts/try_inputs.py --config experiments/E031-position-camera-discovery/spring-contact.json --out local/experiments/E031/spring-contact-001 --timeout 180
python3 experiments/E031-position-camera-discovery/observe.py --run local/experiments/E031/spring-contact-001 --out local/experiments/E031/spring-observed-001
```
