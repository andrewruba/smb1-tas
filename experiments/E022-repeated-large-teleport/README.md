# E022 — Repeat the large vine placement and let the camera catch up

## Result

**The large teleport can be triggered again, but the tested inputs cannot chain
it into distant travel or a level ending.** In 627 controller-input entries,
the original large placement always corrects to camera-left on the next active
frame. Nine periodic entries physically return to the vine and trigger another
large placement; each again corrects on the following frame.

Three original-start pinned FCEUX replays independently confirm these examples:

| Selected movie | Later placement | Next frame | Camera result |
| --- | --- | --- | --- |
| [Held LR](candidates/held-lr.fm2) | No repeat after original frame 7499 | Original X7423 corrects to 951 at 7500 | Holding LR does not continuously trigger the vine |
| [Repeated largest jump](candidates/repeated-far.fm2) | Frame 7553: X7423 | Frame 7554: X951 | Camera remains 951 |
| [Two-pixel camera step](candidates/camera-step.fm2) | Frame 7580: X2954 | Frame 7581: X953 | Camera advances 951→953, then Mario corrects to that new left edge |

The last case is a real but tiny camera-state change. Reattachment from the
left leaves saved integer movement 2 while Mario sits on the vine at X1017.
The facing0 placement later leaves the renderer's cached, eight-bit relative X
at 211. On the next frame ScrollHandler consumes that cached position and saved
movement, advances the camera 2 pixels, and immediately clamps Mario. The next cached
relative X is 0, stopping the scroll. It never follows the 2003-pixel gap to X2954.
The facing3 placement instead leaves cached relative X 72, below the 80-pixel
scroll threshold, so its repeated jump gives no camera motion.

The follow-up 209-entry round starts just after the two-pixel step, at 7581,
X/camera 953, Y48. No entry produces another large placement. The planned greedy
sequence therefore stops after one of its maximum four rounds. Some inputs
advance the camera through ordinary movement; those are not teleport gains.
No tested entry starts a flag/axe ending or reaches the next level within its
512-frame horizon. No next-section or full-run saving is claimed; R000 is unchanged.

Coverage is 418 initial entries plus 209 follow-up entries, including explicit
inherited noops. Six automatic direct/restored controls are separate. Full-state
restoration checks pass. The three FCEUX replays match 1536 overlapping native
frames across all 41 common logged fields. These movies are verified only through
frame 8011; later inherited inputs are not validated continuations.

- [Native evidence and reproducible checks](evidence/native-summary.json),
  produced by [summarize_native.py](summarize_native.py).
- [FCEUX instructions, checkpoints and provenance](verification/README.md).
- The code facts and exact pre-trial plans below describe the bounded scope.

This result closes these held/pulsed recovery families at the named states. It
does not establish impossibility for every earlier approach, contact height,
or other game interaction. The 2-pixel state is retained without calling it a
timing gain. No shared harness, ROM, emulator or original record was changed.

## Question and code-backed hypothesis, before trials

Can controller inputs repeat the larger vine placement, advance the camera
before the screen correction, and release Mario near the flag to finish?
Parent record is R000 (displayed axe 17868); setup parents are E019's verified
original-start 4-2 movies. Only controller inputs change. Observers read RAM;
full emulator savestates supply identical branch states.

The verified local disassembly calls ScrollHandler before background collision
and vine placement (`prg.asm:4410–4415`). All ordinary scroll-suppression paths
still perform the offscreen correction (`4165–4235`). PutPlayerOnVine clears
horizontal speed/force and calculates an absolute coordinate from the vine
column and camera-right page (`11424–11455`); it does not add a reusable distance
to the previous position. Climbing can retain the previous Player_X_Scroll
(`4805–4853`), so camera movement must be observed rather than inferred from
zero horizontal speed. Its left-edge guard normalizes facing to2 when within
16 low-byte pixels of camera-left (`11433–11439`). Reaching a large X is not
flag contact: the flag/axe branches require actual collision metatiles.

E020 already tested all 64 gameplay masks for one frame after each of four
large placements. All corrected on the first active frame. This experiment
extends the two low-contact setups over sustained and repeated masks, including
ordinary rightward recovery between LR pulses. The new question is accumulation
and reattachment over time, not whether the known first correction occurs.

Success requires repeated large contacts with useful camera advance and a
persistent release position, followed by actual ending state and correct next
playable section. Track engine4/5 (flag sequence), mode2 (axe), world/level,
camera, player page/X/Y, facing, saved scroll, side timer, vine and parser state.
Next-section frame-rule deficit is unknown. No full-run claim without original-
start pinned FCEUX verification against R000's calibrated endpoint.

## Exact initial family and bounds

| Parent under E019/vine/candidates | Branch consumed | Trigger X | SHA256 |
| --- | ---: | ---: | --- |
| facing3-low.fm2 | 7499 | 7423 | 4b9725eca59207802b5d614576370d5a101db59f787ab2a568c100029443a505 |
| facing0-low.fm2 | 7503 | 2954 | ee52dbd0a947dee769d7b059563a4ea098865dc936c694ffc40ac766165136f7 |

For each parent, evaluate 512 subsequent input rows:

- One inherited noop.
- All 64 combinations of R/L/D/U/B/A held for the entire512 frames.
- Repeated LR pulses lasting 1/2/4/8 frames, alternating with recovery lasting
  1/2/4/8/16/32 frames. Recovery masks: neutral, R, RB, RA, RBA, U. Begin with
  the LR pulse immediately after the branch; truncate the last segment at the
  horizon. This gives 144 periodic entries.

Exactly 209 entries per parent, 418 total; two automatic direct/restored controls
per run are additional. Start/Select are released in edited rows; both opposite
direction pairs, original reset, prefix, controller 2 and later suffix survive.
No adaptive policy or pruning. The family ceiling is 418. Any earlier-approach
or additional recovery family needs an exact separate plan before execution.

Use E021's existing experiment-local native observer unchanged: it extends the
shared bounded harness with required per-frame camera, climbing and parser
fields. Reusing it avoids changing shared tools. Driver/worker, input/config,
runner and ROM hashes are recorded in each run manifest. The pinned nesl build
screens inputs; representative mechanisms receive original-start NTSC/original-
PPU FCEUX checks. ROM SHA256 is
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.

After committing this plan, for each parent name:

```sh
python3 experiments/E022-repeated-large-teleport/generate.py facing3-low --out local/experiments/E022/facing3.json
python3 experiments/E021-other-vines/native/run.py --config local/experiments/E022/facing3.json --movie experiments/E019-code-inconsistencies/vine/candidates/facing3-low.fm2 --out local/experiments/E022/facing3-001
```

Keep bulk traces, generated trial movies, savestates and video in ignored
`local/experiments/E022/`. Retain selected movies, compact evidence and bounded
conclusions here. No trial has run at this initial plan stage.

## First results and bounded camera-repeat extension, before execution

The 418 initial entries completed with direct/restored checks. All correct the
initial large placement on the first active frame. Nine periodic entries later
produce one additional large placement each; all correct again on the following
frame. None reaches a flag/axe ending within its 512-frame horizon.

The two `pulse-4-gap-16-jump` cases reattach with positive saved scroll 2, change
facing 1 to 0, and scroll the camera 951→953 on the correction frame. This is a
measured 2-pixel camera step, not sustained distant travel. For the facing3 parent,
the additional placement occurs at 7580 (X2954), with correction at 7581 (X953).
The other seven repeat entries use facing3 and gain no camera at the correction.

Extend from `local/experiments/E022/facing3-001/candidates/pulse-4-gap-16-jump.fm2`,
SHA256 `848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98`,
branch 7581 (camera 953, X953, Y48). Reuse the exact 209-entry family for 512 frames
from this new state, including inherited noop. At most four sequential rounds
(836 explicit entries) may run. After each round, consider every new large
placement (player page>8 in world3/level1/area_type2/engine8) followed by a
next-frame correction to camera-left in that same area, with y_high1 and
engine8. Choose the candidate whose correction has the greatest camera X,
breaking ties by earliest correction frame then trial ID. Continue only if
that camera exceeds the branch camera; otherwise stop. Next branch consumes
that correction frame, with the selected complete exported FM2 as parent.
Recheck/pin its hash in the round catalog before the next run. This is a greedy
bounded camera-repeat experiment, not an exhaustive reattachment search.

The four-round ceiling is 1254 entries including the initial 418. Compare actual
large-contact and correction frames; later ordinary rightward camera movement
does not count as teleport-driven camera gain. Use the same unchanged native
worker and original-start FCEUX for selected repeated placements. The exact
generator accepts `camera-step --branch FRAME` for these rounds.
