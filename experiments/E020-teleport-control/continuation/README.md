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

## Walking and first-jump results; second-jump plan

The four prescribed walking entries and62 first-jump entries completed with
matching restored baselines. Normal movement reaches X600 at8123; teleport
movement reaches it at8073: a50-frame local lead including the teleport setup.
Both walking controls stop atX626/Y176 against the first stair. Their cameras
differ (normal515 versus teleport426 at8300), so equal world position alone is
not treated as an equivalent continuation state.

Single jumps reach at mostX706/Y96, below the top. The paired
`stair-op09-h24` inputs make their first Y96 stair landing at8159 (normal,
X692) and8110 (teleport, X693), preserving49 frames of local lead. They are the
fixed parents for the next family, under each
`local/experiments/E020/continuation-stair-ROUTE-001/candidates/` directory.
The normal parent SHA256 is
`666ed1850c92546dc8233d5aa8f53fcf20c6f7352644f255177d88acab76c40b`;
the teleport parent SHA256 is
`82a35a799b930b06547a4d8404e1de1b579969e51446378b6fff78fe462825c9`.

Before running this family, commit this plan. Branch immediately after each
observed landing: normal8159, teleport8110. Horizon8500. Two controls per route:
inherited no-op and continuous Right+B through8500. Add one second Right+B+A
jump after delay0,3,6,9,12,15,18,21,24,27,30,33,36 frames from branch+1, for
12,24 or40 frames. All other suffix rows through8500 use Right+B. This is39
jump variants plus two controls,41 per route; cumulative explicit budget148/800.
No Down or pipe selection is tested yet. Record actual stair clearing, first
X784/X800/X864 crossings, and grounded states for a later pipe-entry family.

Generate `second ROUTE`, then run the native observer against that route's
`stair-op09-h24.fm2`, writing `continuation-second-ROUTE-001`. No second-jump
trials have run at this plan stage. First-jump generator identifiers were fixed
from literal plus/minus to filename-safe p/m before trials; input windows did
not change. A mistaken config-as-movie invocation was rejected by header
validation before emulator launch and did not consume a trial.

## Second-jump results; return-to-pipes plan

Both routes clear the staircase and run over the roof using `second-d00-h24`.
Normal crosses X784 at8196 and X928 at8254; teleport crosses at8147 and8204.
Both eventually drop beyond the roof toX978/Y176: normal8305, teleport8264,
a41-frame lead. The teleport's different camera phase coincided with an extra landing
atX980/Y48 on8225 before its final drop; world-X crossing gains therefore did
not transfer unchanged to this grounded comparison.

The selected parents are `second-d00-h24.fm2` under each
`local/experiments/E020/continuation-second-ROUTE-001/candidates/` directory.
Normal SHA256: `ac12ec572664de383d24d126c6752303a81995abb1b8d97c3f965badad138fc4`.
Teleport SHA256: `130f2df00c9220c866478afb59f23bac4a9bbaf3cb084eb3bdcaa7ef0a863224`.

Source (`prg.asm`:1104–1107,11515–11537) says this ground warp's pipes lead
left-to-right to8,7,6. Correct8-1 therefore requires returning to the left pipe
nearX800. The camera has reached the warp region (normal770, teleport769)
before these selected branches. WarpZoneControl is not logged by this observer;
the actual next world/level must confirm correct destination.

Commit before running the `return` family. Branch8305 normal or8264 teleport;
horizon8700. Two controls per route: inherited no-op and Left+B throughout.
Test Left+B+A beginning branch+1+delay for delay0,3,6,9,12,15,18, held12,24 or40
frames, with Left+B on all other rows through8700. These21 jump variants plus
two controls are23 per route, cumulative194/800 entries. This first return
family aims to land on a pipe and records leftward obstacle/landing states;
it makes no Down input and cannot itself establish8-1 entry. Generate
`return ROUTE` and use the selected parent above with output
`continuation-return-ROUTE-001`. No return-family trials have run yet.

## Return results and next pipe-top jump

Both23-entry return batches completed. `return-d12-h24` lands on the right
pipe at8353/X927/Y128 (normal) or8312/X928/Y128 (teleport), retaining41 frames.
Their original-start parents are the correspondingly named movies under
`continuation-return-ROUTE-001/candidates/`. No pipe entry is claimed yet.

The next `bridge` family branches at those two landings, with horizon8850.
Hold Left+B throughout except a Left+B+A jump starting branch+1 plus
delay0/1/2/3/6/9, held12/24/40 frames.18 variants plus inherited noop per
route,38 entries; cumulative continuation count232. The nearby overhead roof
can shorten the jump, so measure actual middle/left pipe landings rather than
assuming one jump crosses both. No Down input is included. This family is
committed before execution and uses the unchanged native observer.

## Middle-pipe result and left-pipe hop plan

The38 bridge entries completed. The paired `bridge-d00-h12` reaches the
middle pipe at8391/X870/Y128 normal and8350/X871/Y128 teleport, still41
frames apart. Later jump delays diverge, so this comparison uses the matched
immediate jump. These two original-start movies, under their respective
`continuation-bridge-ROUTE-001/candidates/`, are the next parents.

Commit the `leftpipe` family before trials: branch8391 normal or8350 teleport,
horizon8850; Left+B throughout except a Left+B+A jump after delay0/1/2/3/6/9,
held12/24/40 frames.18 variants and inherited noop per route,38 entries,
cumulative270/800. Record actual left-pipe landing before selecting a separate
Down-input family. No pipe-entry or correct-destination result is assumed.

## Left-pipe landing and entry plan

Both19-entry leftpipe batches completed. The immediate12-frame jump lands on
the left pipe at8429/X813/Y128 normal and8388/X814/Y128 teleport. Select
`leftpipe-d00-h12.fm2` from each batch as the entry parent.

Commit before execution: `entry` branches at8429/8388, horizon9100. After
0..6 frames of Left+B, hold Down, Left+Down, Right+Down, or Left+Right+Down
for32 frames, then Right+B through9100.28 variants plus inherited noop per
route,58 entries, cumulative328/800. These are ordinary controller masks;
simultaneous directions remain intact. Score actual mode1/task3/engine8,
world7/level0, area type1, destination48, entrance0 as correct8-1 readiness,
not merely a pipe animation or new world-number value. Compare first readiness
on the original movie clock and preserve the paired Down-only route if valid.

## Final result: verified next-area saving

All 328 explicit continuation entries completed across 14 native batches
(316 distinct input-movie hashes). Every restored baseline and inherited noop
matched its direct baseline. In the entry family, Down-only delays 0..5 reach
correct 8-1 at the same frame for their route; delay 6 and all sampled combined
horizontal+Down masks fail to enter within the horizon. Six successful entries
per route do not mean six different arrival times.

The retained pair uses `entry-d00-d`: immediate Down for 32 frames after the
left-pipe landing, then Right+B. Original-start pinned FCEUX replay through 8700
confirms the complete selected paths and correct destination:

| Event | Normal | Teleport | Local lead |
| --- | ---: | ---: | ---: |
| Shared warp-area arrival | 7885 | 7885 | 0 |
| First X600 | 8123 | 8073 | 50 |
| First selected stair landing | 8159 | 8110 | 49 |
| Far-side floor | 8305 | 8264 | 41 |
| Left-pipe landing | 8429 | 8388 | 41 |
| Correct 8-1 control-ready | 8647 | 8605 | **42** |

At both 8-1 arrivals: world7/level0, mode1/task3/engine8, area type1,
area pointer48/entrance0, X40.0/Y176, horizontal speed/force0, camera0,
interval1. Thus the 41-frame pipe-approach lead becomes a two-frame-rule,
42-frame next-area saving. This includes the teleport's 10-frame setup cost.
These selected comparable fields do not imply identical full emulator state
or prove either route is optimal. The teleport itself skips horizontal distance
over ordinary ground; staircase and pipes are passed using ordinary jumps.

R000's calibrated corresponding arrival is 7933. The teleport route is still
672 frames later, so this is **not a full-run improvement or record candidate**.
No continuation beyond the verified 8700 horizon is claimed, even though the
full FM2 retains an inherited suffix. No record promotion occurred.

Retained movies: [normal](candidates/normal-to-8-1.fm2) and
[teleport](candidates/teleport-to-8-1.fm2). See the appended
[FCEUX summary](../verification/evidence/continuation-summary.json) and
[checkpoints](../verification/evidence/continuation-checkpoints.csv).
They preserve the original mechanism/media evidence without replacement.

`python3 experiments/E020-teleport-control/continuation/summarize.py` rechecks
all native manifests, traces, controls and movies before regenerating the
cumulative compact catalog. Its extension from 148 to 328 entries is explicitly
committed with these final results. `verification/continuation.py` rechecks the
separate immutable FCEUX evidence. Neither command runs new trials.
