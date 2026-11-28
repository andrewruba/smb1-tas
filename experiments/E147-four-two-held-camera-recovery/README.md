# E147 · Build running speed before the 4-2 camera hold ends

E122 enters the correct source pipe on 7161. The earlier
boundary requires an actual correct latch by 7160 and World 8
pipe by 7710. E130 advances beyond the position projection at
the X800 stacked bricks, but its best camera hold ends at
X812.625 with camera 681. The next useful separation needs
X813 at that camera position.

E130 runs a fixed length of simultaneous Left+Right+B on the
lower strip before reaching running speed. A different order
can select doubled friction from the old facing, then use the
running cap on the following ground update. The finite screen
uses every combination of Left, Right, Up, Down and B while
Mario is on that strip. Its objective is integer separation
132 at the last held update, together with enough rightward
motion to preserve the ordinary downstream position gate.

Reconstruct the 900 archived E130 lower-strip poses at 6934.
Merge only exact position, movement and timer states. From
Y112 ground, use the verified E108 horizontal step with the
game's grounded Down filter. The side timer decrements before
movement. Keep the camera fixed while it remains positive.
Record the last held update at timer 1. Check the arithmetic
against all matching pinned E130 ground updates before the
search. This model stays on the X800–831 strip and omits any
new side or foot collision after the starting landing.

Allow up to 12 million transitions. Rank last-hold states by
the actual separation and their projected forward position
on 6982, granting up to two raw units of acceleration per
update until 40. Native replay at most 16 unique leaders
through 6943 and verify separation after the camera resumes.
Any new useful position and separation earns a separate
bridge and pipe continuation. Score actual 8-1 and full-run
displayed timing only after original-start FCEUX verification.

```sh
python3 experiments/E147-four-two-held-camera-recovery/recover.py screen
python3 experiments/E147-four-two-held-camera-recovery/recover.py replay
```

Keep bulk results under ignored `local/experiments/E147/`.

## Observations and replay

The source calculation matches nine pinned parent updates.
The 900 archived landings give 55 distinct starting states.
Across 127,776 transitions they produce 12,753 last-hold
states. None reaches 132 pixels of separation. All 16 native
replays match the predicted last-hold frame, position, speed,
force and camera.

The [closest replay](candidates/last-hold.fm2) reaches
X812.625/camera 681 at raw 24 on 6938. The 3/8-pixel deficit
matches the previous bound. On 6939 Mario advances to
X814.1875, but the camera also advances to 683. The
separation stays 131 while speed builds to raw 28 on 6943.
No branch earns a bridge or entry continuation.

Pinned FCEUX 2.8.0 matches all ten original-start full game
RAM observations across the selected hold and recovery.
[Compact evidence](evidence.json) pins the compared runs.

```sh
cp experiments/E147-four-two-held-camera-recovery/candidates/last-hold.fm2 local/experiments/E147/near.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E147/near.fm2 \
  --out local/experiments/E147/fceux-near-repeat --start 6934 --end 6943
```
