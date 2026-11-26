# E020 — Independent original-start replay and short video

All runs use the pinned FCEUX2.8.0 binary, original NTSC PPU and original ROM.
The observer reads RAM and registers execution callbacks without modifying game
state. Selected movies replay from their original reset sequence, not a supplied
savestate. `trace.py` refuses an existing output directory and records hashes.

The [compact evidence](evidence/summary.json) verifies three mechanisms:

- At7895, the generated entrance vine uses pointer$0504. Climbing LR moves X57
  to71, sets facing0, then the invalid table placement sets X202. Page0 and
  camera0 remain unchanged. The next active frame retains202; Mario lands at
  Y176 on7914 and stays there through8250 with neutral input. This is145 pixels
  from the previous frame, including131 pixels beyond the normal side-switch.
- Pause retains the original huge page28 teleport on7500–7544 while the game
  frame counter stays188. Unpausing on7545 advances the counter and immediately
  clamps to camera-left X951. Frozen duration is not active traversal.
- At8-3's pole on14489, raw LR input is3 and facing is2 at `FlagpoleCollision`.
  By `PutPlayerOnVine`, facing is1 and engine4. The table therefore receives the
  ordinary index despite the contradictory input.

The short local-only video is
`local/experiments/E020/video-durable-001/durable-teleport.mp4`.
It shows source frames7890–7945 at12 frames/second (about one-fifth game speed),
with half-second holds at either end. The game image is enlarged3× using
nearest-neighbor scaling; there is no audio. It shows the persistent rightward
relocation and safe landing. It does not establish a wall/gap skip: the landing
is on ordinary continuous floor beneath the mushroom platform.

The independent media replay agrees with the mechanism trace throughout their
overlap. Its source PNG hashes and output MP4 checksum are retained in the
compact evidence. Video and screenshot sequences remain ignored/local-only.

Reproduce using fresh output paths:

```sh
python3 experiments/E020-teleport-control/verification/trace.py --movie experiments/E020-teleport-control/placement/candidates/durable-145.fm2 --out local/experiments/E020/video-durable-NEW --start 7890 --end 7945 --capture-all
ffmpeg -hide_banner -loglevel error -n -framerate 12 -start_number 7890 -i local/experiments/E020/video-durable-NEW/frame-%d.png -vf 'scale=768:720:flags=neighbor,tpad=start_duration=0.5:stop_duration=0.5:start_mode=clone:stop_mode=clone' -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 60 -movflags +faststart local/experiments/E020/video-durable-NEW/durable-teleport.mp4
```

`summarize.py` without arguments rechecks hashes, exact events and saved compact
evidence. Its `--write` mode creates fresh evidence and refuses replacement.
These bounded replays are separate from input trial counts and do not establish
a full-run timing improvement.

## Appended matched-route verification

Two additional original-start FCEUX runs verify the selected normal and teleport
continuations from frame 7885 through 8700. The normal route reaches correct
playable 8-1 at 8647; the teleport route at 8605, saving 42 frames including setup.
Destination, player position/speed, camera and interval phase match at arrival.
The selected entry-family native traces agree with all 38 common fields over
271 normal and 312 teleport frames. R000 reaches the same event at 7933, leaving
this exploratory teleport route 672 frames slower overall.

The appended [summary](evidence/continuation-summary.json) and
[checkpoints](evidence/continuation-checkpoints.csv) are separate from the
original mechanism and media evidence. `continuation.py` checks them by default;
`--write` only creates fresh files. This is bounded section verification, not
full-run completion, equality of every emulator byte, or optimality evidence.

```sh
python3 experiments/E020-teleport-control/verification/trace.py --movie experiments/E020-teleport-control/continuation/candidates/normal-to-8-1.fm2 --out local/experiments/E020/fceux-continuation-normal-NEW --start 7885 --end 8700
python3 experiments/E020-teleport-control/verification/trace.py --movie experiments/E020-teleport-control/continuation/candidates/teleport-to-8-1.fm2 --out local/experiments/E020/fceux-continuation-teleport-NEW --start 7885 --end 8700
python3 experiments/E020-teleport-control/verification/continuation.py
```
