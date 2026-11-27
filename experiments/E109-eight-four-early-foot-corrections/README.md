# E109 — Start the raised-pipe foot corrections earlier in 8-4

R000 enters the raised pipe on 16184 and reaches playable fish-room
control on 16354. The best retained earlier Down attempt is at
X2435.9375 on 16183. Its ordinary alignment needs at least X2436
and a valid landing with Down. A useful candidate must advance
actual fish-room control and then the 17,868-frame displayed axe.

[E096](../E096-eight-four-inner-pipe-support/README.md) verifies
successive rightward foot corrections to X2424/Y95 on 16168.
It then lands on 16169 at X2423/Y96. That trail uses a jump
starting on 16134. [E088](../E088-second-room-startup-force/README.md)
reaches the preceding floor on 16131 and used its earlier
takeoffs with a fixed late walljump pattern. Try the earlier
floor with leftward input timed to the first descending overlap,
then check whether a neutral or Right update can keep moving
direction left while the horizontal speed remains near zero.

In the verified PRG0 code, `DoFootCheck` processes a descending
foot overlap before the side samples. A foot sample with Y's
low nibble at least 5 uses the moving direction for
`ImpedePlayerMove`. If moving left and raw speed is nonpositive,
the correction can add one pixel right while clearing horizontal
speed. Neutral air input can preserve the moving direction.
Once Mario reaches Y96, the valid foot landing takes a different
path, and the side probe can remove a pixel on that same update.
Earlier corrections could give Mario a deeper foothold with
enough time to jump again. This is a hypothesis to measure.

## Scout

Use E088's verified [one-hop movie](../E088-second-room-startup-force/candidates/one-hop-past-plant.fm2)
from the original start through 16131. Mario is on the floor
at X2341.0625/Y176, moving right at raw 40, force 72. Jump on
16132–16135 holding A for 27–35 updates. Keep Right+B through
the takeoff and choose continuous Right+B, a coast after eleven
jump updates, or the same coast with one Right update on 16157.
At 16164, 16165, or 16166 use one Left update, two Left updates,
or one Left then one Right. Between 16164 and the horizon use
neutral horizontal input outside of that pulse. Preserve
scheduled A. Use the original game, Controller 1 only, and
read-only state observations. Keep Controller 2 and the original
reset. The ceiling is 972 changed histories and 54,117 native
updates, including the direct and restoration controls.

Through 16170 record the first rightward displacement with
speed zero, moving direction left, collision bits 253 and side
timer 16. Record Y96 ground, contact time and position separately.
Compare the depth with E096 at the same time. A deeper or earlier
viable foothold earns an independent pinned FCEUX replay and a
separate tested continuation to the pipe. Qualifying ordinary
left-to-right progress from a support must still fit within
2.5 pixels per update through 16183.

```sh
python3 experiments/E109-eight-four-early-foot-corrections/search.py --check
python3 experiments/E109-eight-four-early-foot-corrections/search.py
```

Bulk observations and unselected movies stay under
`local/experiments/E109/`.

## Follow-up from the earlier footholds

The scout completed 972 changed histories with 144 first
correction markers and 222 reported first Y96 supports. It
reached airborne X2424/Y95 on 16167 and grounded X2423/Y96
on 16168, each one update before the E096 witness. An earlier
history grounds at X2421 on 16166. Test those two footholds
and the intermediate X2422 on 16167. Include a second
16166 movie with a different horizontal force.

Use all four exact scout movies through their first specified
landing. Take off on the next update, or wait one update with
Left, Left+Right or Right. For the fresh A update choose
neutral, Left, Right or Left+Right. Hold A for three to six
updates. Begin Right+B one, three, five or seven updates
after takeoff and coast in between. Preserve A through its
scheduled hold. On 16183 use Down or Right+Down+B, then Down
alone through 16185. Retain the original later inputs.

Each batch has at most 512 changed histories before duplicate
removal. Observe the actual pipe and fish room through 16420.
Record the earlier path and the closest changed pose on 16183.
The original-start pinned FCEUX replays of those selected
movies will check the actual contact and the closest approach.

```sh
python3 experiments/E109-eight-four-early-foot-corrections/follow.py --check
for seed in shallow middle deep force; do
  python3 experiments/E109-eight-four-early-foot-corrections/follow.py "$seed"
done
```

## Verified result

The [earlier deep foothold](candidates/early-deep-ground.fm2)
makes four rightward foot corrections on 16164–16167. It
reaches X2424/Y95 with raw speed zero, then lands on 16168
at X2423/Y96 with cached speed 1. Pinned FCEUX confirms
the one-update gain over E096's equal-depth footing.

All 2,048 follow-up histories completed. At the deadline,
1,182 states were grounded at Y64 in the existing room.
The [closest approach with Down still effective](candidates/closest-return.fm2)
is X2425.25/Y64 at raw speed 17 on 16183. It is 10.75
pixels short of the X2436 alignment. No changed history
entered the raised pipe through 16190 or reached playable
fish-room control through 16420.

Pinned FCEUX 2.8.0 replays both selected movies from
power-on and agrees with 435 watched values across 29
native observations. The replay horizons are in this
room. No displayed finish improvement was measured.
[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E109-eight-four-early-foot-corrections/candidates/early-deep-ground.fm2 \
  --out local/experiments/E109/fceux-deep-ground-001 --start 16131 --end 16170
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E109-eight-four-early-foot-corrections/candidates/closest-return.fm2 \
  --out local/experiments/E109/fceux-closest-001 --start 16131 --end 16420
python3 experiments/E109-eight-four-early-foot-corrections/catalog.py
```
