# E020 — Carrying the controlled displacement through the warp area

## Plan before trials

Question: does the verified in-screen vine displacement produce useful later
progress compared with leaving the same arrival normally, and can that progress
survive the staircase, warp-pipe selection and correct8-1 arrival?

The comparison begins from the same original-start E019 vine approach, not a
deliberately delayed normal side-switch control. `facing3-high.fm2` first reaches
normal warp-area control at7885, X75/Y152. The teleport route adds a short
leftward return and side switch, then rewrites X57 to202 on7895. It retains the
same player page and remains inside the viewport. Neutral continuation lands on
the ground atY176 at7914. Root's FCEUX verification confirms this mechanism.

| Route | Parent | SHA256 | Branch |
| --- | --- | --- | ---: |
| Direct normal | `experiments/E019-code-inconsistencies/vine/candidates/facing3-high.fm2` | `e28efff0e07b0362575287a1cff34e00df86562cf9f7a883a3ca2772a9fd5902` | 7885 |
| Teleport | `local/experiments/E020/height-001/candidates/teleport-u000.fm2` | `a0c7db25ae4707b0ece61a1ddd279217541e38a4096d4f7d4d1c6c1a3c2e11e4` | 7895 |

The two branches differ because the teleport's10-frame setup cost must count.
All positions and arrivals are measured on the original movie clock. Neither
route is claimed to beat R000: this exploratory vine approach reaches the warp
area roughly600 frames behind the baseline wrong-warp route.

The loaded area's level objects are `L_GroundArea16`
(`external/smb1-disassembly/src/levels/objects.asm`:319–325). The staircase near
X640–783 rises fromY192 to80; its loader uses the step-height/row tables
(`prg.asm`:3712–3729). The overhead row begins nearX768 atY64, while the three
warp pipes are atX800,864,928 with topsY160. These coordinates guide a bounded
jump test; actual collision/landing evidence determines whether it works.

### Walking pilots

For each parent, two explicit entries: inherited no-op, or continuous Right+B
from branch+1 through8300. `walk normal` therefore edits7886..8300, and
`walk teleport` edits7896..8300. Controller2, reset commands and other rows are
unchanged. These4 entries establish obstacle timing, movement state and first
X600 approach. Use the E020 native observer; both direct/restored baselines are
additional controls. If a route cannot reachX600, do not manufacture a search
anchor: record the blocking geometry and commit a revised family first.

### First-stair jump family

After the walking pilots, take each `right-b.fm2` as its own parent and keep
the same branch/horizon. Define its anchor deterministically as the first
after-frame sample with worldX>=600, mode1/task3/engine8 in that pilot trace.
The generator checks the completed trace hash before reading it. This is a
predefined extraction rule from a fixed control, not an adaptive in-emulator
search policy.

Replace Right+B with Right+B+A for24 or40 frames, starting at
anchor+offset, where offset is -12,-9,-6,-3,0,3,6,9,12,15,18,21,24,27,30.
There are30 single-jump variants plus an inherited walking no-op for each route.
No second jump, braking, Down, Start or Select is added in this family. The
two31-entry batches plus four walking entries use66 explicit entries, under an
800-entry continuation budget inside E020's alternate-vine allocation.

Record firstX600/X640/X720/X784 crossings, Y/state and camera at each, landing
states, and end-of-horizon position. Equal X or temporary leads do not establish
equivalent continuation states. Any useful route through the first stairs may
need a separate committed second-jump/pipe family. Correct8-1 readiness and
eventual full-run timing remain unmeasured until actually reached. End8300 is
for finding a foothold, not a full-run finish horizon.

### Reproduce after the plan commit

For each `ROUTE` (`normal` or `teleport`), generate the walking config and run
`experiments/E020-teleport-control/native/run.py` with the parent from the table:

```sh
python3 experiments/E020-teleport-control/continuation/generate.py walk normal --out local/experiments/E020/continuation-walk-normal.json
python3 experiments/E020-teleport-control/native/run.py --config local/experiments/E020/continuation-walk-normal.json --movie experiments/E019-code-inconsistencies/vine/candidates/facing3-high.fm2 --out local/experiments/E020/continuation-walk-normal-001
python3 experiments/E020-teleport-control/continuation/generate.py walk teleport --out local/experiments/E020/continuation-walk-teleport.json
python3 experiments/E020-teleport-control/native/run.py --config local/experiments/E020/continuation-walk-teleport.json --movie local/experiments/E020/height-001/candidates/teleport-u000.fm2 --out local/experiments/E020/continuation-walk-teleport-001
```

Then generate each `stair ROUTE` config and use
`local/experiments/E020/continuation-walk-ROUTE-001/candidates/right-b.fm2`
as its explicit parent, with output `continuation-stair-ROUTE-001`.
All output paths must be fresh. No emulator trials have run at this plan stage;
root commits this definition before either family. Selected effects require
independent original-start FCEUX replay; this arm runs native screening only.
