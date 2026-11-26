# E021 — 2-1 vine control

**Verified result: persistent 145-pixel placement at X1466, with a live route
across the following pit using its overhead brick bridge.** The earliest
retained placement is frame8722,30 frames earlier than the first setup. It
still reaches the pit's far boundary41 frames later than the unchanged
warpless reference. A later bounded controller beam completes the level:
18,928 expansions find the ending at9513 and playable2-2 at10716,231 frames
later than reference10485. Original-start pinned FCEUX confirms both the
placement and completed route. No R000 gain was found. The retained
[completed level](candidates/completed-level.fm2) is verified through this
next-level start, not its later inherited suffix. See the separate
[completion evidence](../finish/README.md).

The original grid notes below predate that finishing extension; these notes and
the per-trial catalog are native evidence unless explicitly appended later.

## First family, before trials

Parent record R000. Research parent is the unchanged HappyLee/Mars608 warpless
movie `local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2`,
SHA256 `a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
The native reference replay reaches 2-1 at8096 and spawns its vine at8646:
player X1321.375/Y76, speed40, facing2, camera1186, size0/status2. It does
not attach before continuing right. These are observed reference states.

Source predicts facing0 placement at X1466 for the vine at X1328 (page5,
column3); its odd-page collision pointer does not invoke the page rewrite.
The initial camera would clamp that destination. A camera-left value at least
1227 is needed to keep X1466 within camera-right minus16. The earlier left-edge
facing guard also must pass. The nearby source geometry has blocks at
1344–1375/Y80 and 1360–1407/Y144, followed by a gap at1472–1535; X1466 is
before that gap, not evidence of crossing it. Actual contact and terrain
outcomes must be observed. Attachment with player Y<32 can start auto-climb;
that must be distinguished from freely controllable same-area traversal.

The initial `return` family branches immediately after vine spawn at8646,
horizon8900. Preserve the original prefix, reset sequence and controller2.
For each lead0/8/16/24/32, hold Right+B from8647 for `lead` frames, then
Left+B for96 frames, then neutral through8900. One control uses that return
without a jump; variants replace Left+B with Left+B+A for12 or24 frames,
starting0/8/16/24/32/40/48 frames after the leftward segment begins.
There are5 controls and70 jump variants plus inherited noop:76 explicit entries.
Full savestate restoration, direct/restored baselines and noop comparisons are
additional controls. No game-memory writes or input sanitization are used.

Objective: create a reproducible attachment and measure actual camera, facing,
climb timer, height, and survival. This is an attachment/return family; it does
not yet inject LR or claim a teleport. A later exact family will branch from a
selected observed attachment after this plan and results are committed.
The arm's total ceiling is4096 explicit entries. Frame-rule deficit and
next-playable timing are unmeasured at this stage.

After root commits this plan:

```sh
python3 experiments/E021-other-vines/two-one/generate.py return --out local/experiments/E021/two-one-return.json
python3 experiments/E021-other-vines/native/run.py --config local/experiments/E021/two-one-return.json --movie local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2 --out local/experiments/E021/two-one-return-001
```

Use the committed E021 observer because per-frame attachment/camera/height and
player-size fields are needed. The shared bounded harness remains unchanged.
No trials have run at this plan stage.

## Return results and placement family

All76 return entries completed. Three attach; the remaining73 do not attach
within8900. `return-r08-j16-h24` attaches at8725 on the right side, moves to
X1321/facing1 at8749, then neutral clears the side timer at8751. Y48 and
camera1234 remain stable through8900. `return-r16-j24-h24` similarly reaches
X1321/Y48/facing1/timer0 at8759, with camera1256. Both camera positions contain
the predicted X1466 destination. The third attached variant remains on the
right side and is not selected for this first malformed-facing test.

Next commit the `placement` family before execution. Two setup parents under
`local/experiments/E021/two-one-return-001/candidates/`:

- near: `return-r08-j16-h24.fm2`, branch8751,
  SHA256 `176c3820cd3b6a15e21f49607880c6d81c0ae7e7767eb783fc1422b9c01ab0ae`;
- far: `return-r16-j24-h24.fm2`, branch8759,
  SHA256 `ed8b5a43f016e5f5d23e58b546cc9ea0b7aa8c564f003143f490c0184e560d6f`.

For each parent, horizon9300. From branch+1 hold Up for0..40 frames step2,
Down for1..12 frames step1, or Up+Down for2..16 frames step2. Follow with one
frame of Right, Left+Right, Left+Down+Right, or Left+Right+Up+Down, then neutral
through9300.41 height preparations ×4 pulse masks plus inherited noop gives
165 entries per setup,330 total; cumulative arm406/4096. Measure actual facing,
attachment, displacement, camera clamp, terrain landing, survival, and any
cloud-area/ending transition. The Right pulse is the same-height normal-side
control. Up+Down remains intact. No claim depends on the pulse still occurring
while attached; loss of attachment and forced auto-climb are recorded outcomes.

Generate `placement --setup near` / `placement --setup far`, with configs
`two-one-placement-near.json` / `two-one-placement-far.json`, and run E021's
observer with the matching parent above and fresh output directory
`two-one-placement-near-001` / `two-one-placement-far-001`. This plan awaits
root's commit before running either batch.

## Placement result and bridge continuation plan

Both165-entry placement batches completed. Each has90 changed entries that
reach X1466 and retain it through9300,30 ordinary-side controls that do not,
and44 entries that take the high auto-climb path. The inherited noop is
additional. Near `u00-lr` gives X1321→1466 at8752/Y48, then state0 at8753;
its camera remains1234. The destination's right foot overlaps the raised
brick row at1472–1535/Y80, so this landing is at that bridge's left edge.
It is not yet a demonstrated crossing of the entire floor gap1472–1535.
Up preparations through18 frames retain engine8; the later sampled Up holds
start auto-climb before the pulse. Down preparations cannot descend belowY48
in this setup because of the supporting block row. Source terrain is confirmed
in the captured branch RAM, not inferred only from sprites.

Next `bridge` family compares the immediate LR relocation to its ordinary
Right-side control. Both derive from the same frame8751 setup; each gets one
pulse on8752 and neutral on8753. Parents in
`two-one-placement-near-001/candidates/`:

- teleport `u00-lr.fm2`, SHA256
  `3845f4627fdffdc2b6d9cc382c6eab0b02ef8cbc3af31697950403077510c458`;
- normal `u00-r.fm2`, SHA256
  `633771a814970f692427e99f85535e0cd6282c8e62d62201bda4e3b5b58fee74`.

Branch8753/end9300. Inherited noop and continuous Right+B are controls.
Other variants hold Right+B except one Right+B+A jump starting8754+delay,
delay0..100 step4, held12/24/40.78 jump variants plus two controls are80
per route,160 total; cumulative566/4096. The same finite family is applied to
both parents. Score actual landing past X1536, subsequent collision obstacles,
alive playable state and any real ending event. A local win against the
already-attached normal control does not include the return-to-vine cost;
compare reference trajectory at each diagnostic crossing separately. The
unchanged warpless movie reaches playable2-2 at10485; no new next-level gain
is yet claimed. Commit this definition before running either bridge batch.

## Bridge result and earlier-attachment plan

Both80-entry bridge batches completed. All79 active teleport continuations pass
X1536 alive; only5 active normal variants do. Earliest threshold crossing is
8803 teleport versus8856 normal (53 frames after a shared already-attached
setup). Teleport continuous Right+B walks over the raised bridge, then lands
beyond the floor pit at8838/X1624/Y176; it later stops atX1634 against another
obstacle. This is a useful live continuation, but not a teleport across the
whole pit. The unchanged warpless reference reaches X1536 at8732,71 frames
earlier than this selected teleport route, with different height/speed.

Two independent finite setup refinements are defined before execution:

1. `reset`: parent `return-r08-j16-h24.fm2` (hash above), branch8725 at its
   first right-side attachment, horizon9300. Neutral8726, Left8727,
   neutral8728, then Right/LR/LDR/LRUD on8729, neutral afterward. Four variants
   plus inherited noop =5 entries. This removes the observed wait for the
   climbing side-switch timer rather than changing game memory.
2. `refine`: original warpless parent (hash above), branch8646/end8850.
   Right+B lead0..20 step2, then Left+B for96 frames and neutral afterward.
   During the leftward segment, one Left+B+A jump starts after12/16/20/24/28/32
   frames and lasts20/24/28 frames.11×6×3 variants plus inherited noop =199
   entries. This refines attachment timing around the successful return family;
   it neither assumes attachment nor discards later useful setup states.

Combined cumulative arm count after both planned families:770/4096. Score
first actual attachment, camera support, controllable height and survival;
any selected earlier attachment needs another committed pulse family. Root
commits this plan before either run. Config/output names are `two-one-reset`
and `two-one-refine` with the usual `.json`/`-001` suffixes. No earlier ending
or next-level improvement has been found in the completed horizon.

## Refined setup and final bounded continuation

The5 reset entries confirm neutral/Left/neutral/LR changes the placement from
8752 to8729,23 frames earlier than the first retained setup. LR and LDR land
atX1466/Y48; LRUD initially givesY47 then lands atY48. The normal Right control
stays on the vine. The199 refinement entries produce69 attachments; earliest
is8718 for `refine-r10-j12-h20` and `refine-r10-j12-h24`, atX1335/Y48,
facing2/timer24, camera1240. No assumption of global optimality follows.

One final family is defined before execution. Parent is
`local/experiments/E021/two-one-refine-001/candidates/refine-r10-j12-h20.fm2`,
SHA256 `016dbc130e6b33c5fd19d9341ae0bdb34e6f2b9837d300bcd178be4343a44597`.
Branch8718/end9500. Neutral8719, Left8720,
neutral8721, then either Right (ordinary) or LR (teleport) on8722, neutral8723.
For each route, hold Right+B from8724 onward, either continuously or with one
Right+B+A jump beginning8724+delay, delay0/24/32/40/48/56/72, held12/24/40.
That is22 variants per route plus inherited noop:45 entries, final arm
ceiling815 explicit entries for this defined scope. All inputs are ordinary
controller masks; the early side-timer reset is an input sequence.

Score persistent relocation, bridge crossing, first far-side grounded state,
subsequent obstacles, and any ending event through9500. Compare against both
the common attached state and the unchanged original-start research route.
The selected earliest valid live continuation will be retained for independent
FCEUX replay. No R000/full-run gain is claimed without a valid complete route.

## Final bounded results and verification targets

All815 explicit entries across8 batches completed, with808 distinct movie
hashes. Every direct/restored baseline and inherited noop comparison passed.
Automatic controls and future read-only FCEUX replays are not new input entries.
The full inventory is in [native evidence](evidence/native-summary.json),
[per-trial results](evidence/results.csv), and [checkpoints](evidence/checkpoints.csv).
`summarize.py` checks these files by default; `--write` explicitly refreshes the
cumulative catalog after a new completed family.

The final paired family starts from the same observed attachment at8718,
X1335/Y48, camera1240. Neutral/Left/neutral prepares X1321/facing1/timer0;
LR on8722 gives X1466/facing0 with unchanged page and camera. It is grounded
atY48 on8723. Normal Right on8722 instead gives X1335/facing2 on the vine.
This demonstrates the timer reset using controller inputs; no RAM/ROM patch
or hard-mode level-selection shortcut was used.

| Route/event | Original warpless reference | Final teleport | Final normal control |
| --- | ---: | ---: | ---: |
| First X1536 alive in the main area | 8732 | 8773 | 8826 |
| Selected far-side floor landing | Different trajectory | 8809 atX1626/Y176 | 8876 atX1634/Y176 |

The53-frame crossing lead against the common attached control does not repay
the setup: the unchanged route is still41 frames earlier atX1536. Height,
speed, camera and later terrain outcomes differ, so this is a local coordinate
diagnostic, not a next-level saving or proof of optimality. The teleport itself
ends6 pixels before the floor gap1472–1535; right-foot overlap with its solid
overhead bricks permits landing atY48. It bypasses the upper-platform gap and
enables walking over the floor pit, rather than directly teleporting across
the entire floor pit. [Captured terrain](evidence/terrain.csv) and its
[provenance](evidence/terrain.json) preserve this distinction.

The final family has22 normal and22 teleport variants plus inherited noop.
Only2 normal variants crossX1536 alive; all22 teleport variants do. A later
ordinary jump in `teleport-d40-h40` clears the pipe near1648 and reaches a
grounded edge atX1734/Y176 on8852, then reaches the next obstacle near1828.
That continuation takes damage at8931; the continuous-walk selection takes
damage at8827 while blocked near1634. Neither reaches an ending or playable
2-2 by9500. Some other variants die and respawn; their later coordinates are
not counted as successful continuations. The level's flag is atX3200, well
beyond this vine's fixed X1466 placement, and no ending-state path was observed.
These bounds do not rule out other complete routes or setup combinations.

Selected original-start FM2s for root's pinned FCEUX verification:

- [Fast bridge walk](candidates/fast-bridge-walk.fm2): observe8717–8815;
  attachment8718, teleport8722, immediate grounded retention8723,
  X1536 at8773 and far-side floor landing8809, before its later injury.
- [Fast obstacle jump](candidates/fast-obstacle-jump.fm2): observe8717–8890;
  same teleport, then ordinary jump from8764 through8803 and far-side landing8852,
  before the later injury at8931.
- [Matched normal jump](candidates/fast-normal-bridge-jump.fm2): observe8717–8880;
  normal-side placement8722, X1536 at8826, floor landing8876.
- [Stationary earlier setup](candidates/durable-bridge-edge.fm2): observe8751–9300
  to verify the original placement stays atX1466 without continuing movement.

The initial [bridge walk](candidates/bridge-walk.fm2) and
[normal jump](candidates/normal-bridge-jump.fm2) remain retained as earlier
milestones. All later inherited suffixes are unverified. The research parent
visits worlds omitted by R000, and this arm establishes no faster legal transfer
to R000's finish route; no record promotion is warranted.
