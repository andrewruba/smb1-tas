# E021 — 2-1 vine control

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
