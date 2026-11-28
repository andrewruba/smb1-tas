# E187 · Carry the running 4-2 upper side contact into faster recovery

R000 finishes in 17,868 displayed frames. E122 enters the correct 47/0
source pipe on 7161, then the World 8 pipe on 7711. Seek 132 integer
camera pixels and X911.625 on 6982 before advancing to the correct
source pipe by 7160. Measure actual playable 8-1 and displayed finish
timing for any qualifying route.

## Hypothesis

E183's walking jump produces the eastward side response at camera 680
and carries 132 pixels, but the first upper contact comes on 6924 and
the route reaches only X891.0625 on 6982. Two existing running arcs
reach the eastward upper-row response much earlier. From E130's
`upper-strip-transfer.fm2`, the last eastward response is X800/Y70
on 6922 with camera 681. E147's `last-hold.fm2` uses the later running
jump and reaches X812.625 with camera 681 on 6938. Its grounded
search begins after the upper response and first descent.

`ImpedePlayerMove` refreshes the side timer on a left-side contact
while horizontal speed is zero or negative. A Right input can
change the acceleration fraction while speed remains zero and the
contact continues. Positive speed can start recovery a frame earlier
and lose the last correction. Jointly change the direction before,
during, and after this check. Measure whether a different restart
creates an earlier or sharper lower-row support with time left on
the camera hold. E130 compared single preloads and E147 compared
grounded recovery from already observed supports.

## Bounded controller comparison

Replay the exact E130 movie through 6920 and E147 through 6921.
On the next five updates independently press B, Left+B, Right+B,
or Left+Right+B. Continue with Right+B through 6940. Controller 2
and the original commands carry through all edits. This is 1,024
explicit histories per movie, split into two 512-input batches.
There is one direct and restoration comparison per batch. The
combined native ceiling is 67,774 updates through 6940.

Watch the moving direction, east side correction, stored force,
first Y112 ground, and camera timer. Include only new collision-free
lower-row supports with camera at most 681 for the same grounded
movement calculation checked in E147. Here a support is new when
the frame or tracked horizontal state differs from the archived
E147 starts. Allow all standard direction and B inputs while Mario
remains on the lower strip and the timer is positive. Keep one path
per exact state and frame, up to 12 million modeled advances.
Retain last held positions at timer 1. A model trace is a screening
result until it matches native playback.

Replay up to eight leading distinct supports from their exact
prefixes and movement masks. After the last held sample use Right+B
with a one-update bridge hop on 6944, 6945 or 6946. Compare actual
integer camera separation and X on 6982. The first genuinely usable
lead earns a separately defined gap and pipe comparison. Independently
verify representative new contacts in pinned FCEUX from power-on.
Keep bulk data under ignored `local/experiments/E187/`.

```sh
python3 experiments/E187-four-two-upper-side-release/release.py check
python3 experiments/E187-four-two-upper-side-release/release.py scout --seed early --part 0
python3 experiments/E187-four-two-upper-side-release/release.py scout --seed early --part 1
python3 experiments/E187-four-two-upper-side-release/release.py scout --seed later --part 0
python3 experiments/E187-four-two-upper-side-release/release.py scout --seed later --part 1
python3 experiments/E187-four-two-upper-side-release/ground.py screen
python3 experiments/E187-four-two-upper-side-release/ground.py replay
```
