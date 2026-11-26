# E022 — Repeat the large vine placement and let the camera catch up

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

E020 already tested all64 gameplay masks for one frame after each of four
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

For each parent, evaluate512 subsequent input rows:

- One inherited noop.
- All64 combinations of R/L/D/U/B/A held for the entire512 frames.
- Repeated LR pulses lasting1/2/4/8 frames, alternating with recovery lasting
  1/2/4/8/16/32 frames. Recovery masks: neutral, R, RB, RA, RBA, U. Begin with
  the LR pulse immediately after the branch; truncate the last segment at the
  horizon. This gives144 periodic entries.

Exactly209 entries per parent,418 total; two automatic direct/restored controls
per run are additional. Start/Select are released in edited rows; both opposite
direction pairs, original reset, prefix, controller2 and later suffix survive.
No adaptive policy or pruning. The family ceiling is418. Any earlier-approach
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
