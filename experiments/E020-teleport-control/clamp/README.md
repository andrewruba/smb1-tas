# E020 — Direct controls after the large vine displacement

## Defined before trials

Parent record R000; immediate setup parents are the four original-start E019
movies below. This arm tests whether ordinary next-frame inputs or pausing can
preserve the already produced large page displacement. Only controller inputs
change; observers read RAM and the native worker restores complete savestates.

| E019 parent movie | Consumed branch rows | Recorded displaced position | End horizon |
| --- | ---: | --- | ---: |
| `vine/candidates/facing3-low.fm2` | 7499 | page28/X255, Y48, engine8 | 7589 |
| `vine/candidates/facing3-high.fm2` | 7497 | page28/X255, Y10, engine1 | 7587 |
| `vine/candidates/facing0-low.fm2` | 7503 | page11/X138, Y48, engine8 | 7593 |
| `vine/candidates/facing0-high.fm2` | 7522 | page11/X138, Y31, engine1 | 7612 |

All parent paths are relative to `experiments/E019-code-inconsistencies/`.
The E019 independent FCEUX evidence verifies each listed branch state. This
arm's run manifests will pin parent/config/worker/driver/ROM/runner hashes.
The inherited prefix and controller2/reset command bytes remain unchanged.

For **each** parent, generate exactly66 explicit entries:

1. One inherited no-op, with no edits.
2. All64 combinations of R/L/D/U/B/A on branch+1, then neutral through
   branch+90. Start and Select stay released in this family. Opposite
   directions remain intact. Mask0 is neutral continuation, distinct from
   the inherited no-op.
3. One pause/resume control: Start on branch+1, neutral for44 frames, Start
   on branch+46, then neutral through branch+90. The intended freeze is45
   real frames; actual pause state and game counter must confirm it.

Total264 explicit entries within the512 direct-clamp allocation. Each batch
also has an automatic direct baseline and restoration repeat, counted separately.
No additional masks, windows or adaptive continuation are authorized by this
family definition.

## Code-backed prediction and meaningful outcome

The verified disassembly calls ScrollHandler before background collision
(`prg.asm:4410–4415`). Its scrolling-suppression branches for ScrollLock,
SideCollisionTimer and nonpositive movement still converge on ChkPOffscr
(`4165–4235`); they do not disable the positional clamp. Climbing's lateral
switch adds at most14 pixels and cannot cancel these multi-page displacements.
Auto-climb also invokes ordinary player control (`4476–4487`).

Prediction: every gameplay-mask entry clamps on its first active frame. Pause
can retain the displaced coordinate in frozen real frames, but unpausing resumes
into the clamp. An extended frozen coordinate is not active traversal or a
speedrun saving. Paused RNG still advances as established by E019.

Primary observations are first active frame, player/camera X and page, pause
status, game frame counter, engine/state, area/parser fields, and preservation
or loss of the displacement before any area reset. Do not interpret reset-to-zero
coordinates as movement. These bounded tests do not rule out an earlier setup
with a different vine column or a same-frame power-up interaction.

No source path from a large coordinate alone invokes the flag/axe ending.
The ending arm handles those predicates independently. These results cannot
claim a full-run gain without original-start FCEUX endpoint verification.

## Reproduce after the plan commit

For each parent name from the table (without `.fm2`), choose fresh outputs:

```sh
python3 experiments/E020-teleport-control/clamp/generate.py facing3-low --out local/experiments/E020/clamp-facing3-low.json
python3 experiments/E020-teleport-control/native/run.py --config local/experiments/E020/clamp-facing3-low.json --movie experiments/E019-code-inconsistencies/vine/candidates/facing3-low.fm2 --out local/experiments/E020/clamp-facing3-low-001
```

The experiment-local native worker is used unchanged because it logs the
per-frame pause/game-clock, camera/parser and climbing state absent from the
shared bounded harness. Bulk output remains ignored under local/experiments/E020.
No FCEUX launch is performed by this arm; selected independent checks are
coordinated by the root agent.

## Results

Pending committed plan and execution. No test outcome is assumed here.
