# E505 · Measure the camera reserve on the faster gap-123 4-2 source

R000 is the timing reference. E500 pins a separately
obtained gap-123 plant-free approach with 7/16 more X than
E495. It reaches X1338.875/Y128 at camera X1215 on 7147.
E503's slightly faster gap-122 line reaches X1338.9375 at
camera X1216. E499 bounds added pace with unchanged gap.
Measure the converse at the actual new position and height.

## Bounds

1. Authenticate E500's pinned source movie and complete
   tall-jump archive. Take its genuine small-Mario cap and
   gap-123 states on 7142, including different vertical
   speed and force. Verify the ROM, loaded source metatiles,
   absence of the X1352 plant, and the dry movement trace.
   Use E499's ordered foot, side and scrolling rules with
   E450's favorable preterminal correction allowance.
2. First compare the actual camera through 7160. Then move
   only the hypothetical camera farther west by each whole
   pixel, testing initial gaps 124–132 in order until the
   first allowed mouth. Keep the same vertical and horizontal
   movement origins. These are modeled gap thresholds, not
   achieved controller inputs. Allow six million transitions
   per camera and up to 60 million in total. Report a cutoff
   explicitly. Require a shallow source foot at X1348 or
   later and camera X1216 or earlier before any correction.
3. An actual gap-123 pass earns targeted legal controller
   playback and original-start FCEUX. Verify 47/0 by 7160,
   World 8 by 7710, playable 8-1 by 7912 and calibrated axe.
   Preserve opposing directions, controller 2 and commands.
   Keep bulk traces under ignored `local/experiments/E505/`.

### Finish the first wider cutoff

The first screen completes gaps 123–127. Gap 128 reaches its
six-million cap while processing 7155. Retry 128–132 with
up to 18 million transitions per gap, preserving the existing
origins and model. Stop at the first allowed mouth or a new
cutoff, and keep the initial cutoff separate. This grants up to
90 million continuation comparisons without any new game inputs.

The continuation finishes gaps 128–130. Gap 131 reaches the
18-million cutoff on 7159. Repeat 131 and, if necessary, compare
132 with a cap of 32 million transitions per gap. Keep both
earlier cutoffs in evidence. Only completed smaller gaps support
a minimum modeled separation. Passing the foot check alone is
not proof of Down effectiveness or destination retention.

## Results

The chosen native continuation matches all 112 pinned
FCEUX samples. The ordered model matches 18 movement
pairs, with no nearby actor motion. Fifteen capped native
samples at X1326.375 on 7142 supply 15 distinct origins.

All ten final gap comparisons complete, using **93,827,785**
ordered transitions in the completed comparisons. At actual
gap 123 the farthest modeled shallow foot is X1339.9375 at
camera X1216. Gaps 124–131 each buy another whole pixel and
no terminal mouth. Gap 131 ends at X1347.9375, one sixteenth
short. Gap **132** is the first with both mouth metatiles,
including one allowed X1348/Y128 pose on 7151 at camera
X1216. That case uses a hypothetical nine-pixel change to
the actual camera separation. It gives an upstream setup
target for this fast route. No actual gap-123 origin earns
a Down replay, and no new entry time is established.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E505-four-two-gap-123-camera-reserve
output=local/experiments/E505
mkdir -p "$output"
python3 -B "$experiment/camera.py" > "$output/report.json"
python3 -B "$experiment/camera.py" --continue-at 128 > "$output/wider.json"
python3 -B "$experiment/camera.py" --continue-at 131 > "$output/final.json"
python3 -B "$experiment/camera.py" --report | diff -u "$experiment/evidence.json" -
```
