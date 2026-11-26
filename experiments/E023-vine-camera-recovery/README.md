# E023 — Recover the lift and repeat the vine camera step

## Question and prior evidence

Why did E022 stop after its two-pixel camera step, and can a changed approach
or vine-contact height allow repeated camera advances using controller inputs?
Parent record R000 remains the 17868-frame displayed-axe benchmark. Immediate
research parent is E022 `candidates/camera-step.fm2`, SHA256
`848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98`.
All interventions are controller inputs. Observers read state; experiments
restore complete emulator savestates, preserving original movie prefixes,
reset commands, controller2 and both opposite-direction pairs.

Existing E022 FCEUX evidence reveals a concrete recovery dependency. At7513
Mario lands atY80 on a descending lift in slot3 (ID$27), worldX940, Y112.
He rides it until the jump at7524. At the next correction7581, this lift is
already atY176. The inherited recovery leaves its horizontal span before Mario
falls far enough to land; the fixed A pulse therefore occurs in midair.
The block-buffer contents at7499 and7581 are identical. This indicates a lift-
phase and approach problem, not disappearance of terrain or a repeat lockout.
New instruction observations will verify the decisive platform collision.

Source facts in the byte-identical `external/smb1-disassembly/src/prg.asm`:
`ProcLPlatCollisions`/`SetCollisionFlag` sets grounded state on descending
top contact (10964–11007); `PositionPlayerOnVPlat` sets Mario to platformY−32
and clears vertical speed (11042–11058). `CheckForJumping` needs a fresh A edge
and grounded state (4910–4933). Airborne Right does not change facing
(4781–4789), so E022's facing0 also persists until a suitable grounded/climbing
interaction. Climbing with no lateral input immediately clears the side timer
(4851–4852). At7556 the parent already has ordinary attachment, facing1,
X1017/Y48 and saved scroll2; it need not wait until7580 to switch sides.
ContactY<32 starts automatic cloud-area climbing (11417–11424).

Hypothesis: clear the side timer and change contact height earlier, while the
descending lift is still high; or delay horizontal departure after the existing
camera step to catch that lift and use a fresh jump to rebuild vine attachment.
Success requires a second positive camera step at a real large placement and
its correction, then a playable repeatable setup. Ordinary camera movement is
measured separately. A flag/axe or next-level claim requires the actual game
state, not merely distant X. Frame-rule deficit is unknown; no run saving is
assumed and no promotion without full original-start pinned FCEUX timing.

## Exact initial families, before trials

Both use the same parent movie and original ROM SHA256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.

**Height/early switch:** branch7556, end7716. One inherited noop plus174 entries:
wait neutrally for0/8/24 frames; then choose one of29 vertical preparations
(neutral1, Up1..16, Down1..12 frames); then LR or LRUD for1 frame; neutral to
the horizon. Vertical-only input also clears the climb-side timer. Score actual
height, retained attachment, large placement/camera correction, automatic cloud
entry, lift position and subsequent grounding. Cloud entry is a different
destination, not a repeatable same-area camera setup.

**Lift catch:** branch7581, end7901. One inherited noop plus858 entries. Begin
horizontal R or RB after0..40 neutral frames in steps of4; independently press
A starting branch+16..64 in steps of4 for8/24/40 frames. A during the horizontal
delay is A-only; otherwise it overlays the chosen horizontal mask. No other
buttons are pressed. Score actual lift grounding, fresh jump, safe foothold at
X1024..1088 with Y≤112, normal vine attachment and large recontact. Preserve
useful landing/height states even if no repeated camera step occurs yet.

Exactly1034 initial entries plus four automatic direct/restored controls.
Later adaptive families have a4096-entry reserve but require a concrete,
committed definition before execution. Any beam search requires a separate
explicit action set, depth, width, score, pruning limits and expansion ceiling.
Unused bounds are not a promise to run uninformative combinations.

Use the E023 experiment-local observer adapted from E021's bounded worker,
adding moving-lift positions/collision flags and vertical/input state absent
from the shared harness. Shared tools remain unchanged. The pinned native nesl
build screens inputs; selected mechanisms are replayed from original start in
pinned NTSC/original-PPU FCEUX with read-only instruction hooks.

After this plan is committed, generate each family and choose fresh outputs:

```sh
python3 experiments/E023-vine-camera-recovery/generate.py height --out local/experiments/E023/height.json
python3 experiments/E023-vine-camera-recovery/native/run.py --config local/experiments/E023/height.json --movie experiments/E022-repeated-large-teleport/candidates/camera-step.fm2 --out local/experiments/E023/height-001
```

Use `lift` for the second generator family. Retain selected FM2s, compact
evidence and bounded conclusions here; bulk traces, trial movies, screenshots,
states and video remain ignored in `local/experiments/E023/`. The plan stage
contains no new input-trial result.
