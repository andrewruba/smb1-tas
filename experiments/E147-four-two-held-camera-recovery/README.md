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
