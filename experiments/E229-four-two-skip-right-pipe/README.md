# E229 · Check a warp-roof descent that skips the right pipe

E122 reaches the World 8 pipe on 7711, playable 8-1 on 7933 and the
calibrated displayed axe on 17,868. A correct latch by 7710 may reach
playable 8-1 on 7912. E145 and E162 score roof turns that land on the
right pipe, leaving a descent below the top without that support outside
their return condition. E025 verified one miss on the east side, at
X963.125/Y128 on 7656, but did not screen missed landings as a class.

Use the 912 measured E132 roof run-offs with vertical position fraction
248 and the matched fraction-zero run-offs reconstructed by E162.
Beginning at the first fall from Y32, take all four horizontal mask
classes up to the first Y56–60 pose, using E145's checked ordinary
movement and collision order. Test falling branches only. End a branch
that lands or leaves the modeled neighborhood before that lower band.

The verified floor test takes the first descending Y128–132 check. The
right pipe occupies X928–959 at metatile Y160. Small Mario samples feet
at integer X+3 and X+12, so he first falls past this pipe on its west at
X<916 or its east at X>=957. This comparison asks whether a single fall
past the pipe could preserve enough westward pace for the earlier entry.

For the uninterrupted descent from Y56–60, use the ordinary fall force
and vertical fraction to find the first Y128–132 check. Give every
possible controller history a lower bound on X. Grant an instant reset
of eastward raw speed, two more westward raw units per update, and the
running cap whenever the measured cache permits it. Also grant a full
westward pixel whenever the permitted running step is smaller, without
a speed penalty. In the cleared roof interior, a westward collision
correction requires nonnegative horizontal speed and can advance at
most one pixel. From a possible east miss at X957, grant instant raw
speed -40 and full progress to 7710, even if Mario is too low to enter.
If either side qualifies, define a separate controller replay from its
recorded release and verify actual destination and playable timing.

Maximum 12 million modeled advances and one million retained states per
layer per fraction arm. This does not cover jumping off a second support,
an alternate room route, or a new fall phase from a different initial jump.
No game memory is written. Use the existing pinned E145 controls and
require the method to accept the saved E025 east miss geometry and its
position's lower bound. Keep bulk observations under local/experiments/E229.

```sh
python3 -B experiments/E229-four-two-skip-right-pipe/descent.py
```

## Result

The comparison evaluates 2,370,980 ordinary movement advances at
fraction 248 and 3,477,308 at fraction zero. Both arms start from 912
run-offs. No branch leaves the modeled neighborhood or finds an
earlier support before reaching the lower roof clearance band.
The first Y128–132 check is no earlier than 7657 or 7658, respectively.
The bound accepts the earlier E025 east miss from its separately
observed 7628 departure and reproduces its 18-update fall from Y56.

The closest relaxed west positions at the pipe-top check are
X933.5625 and X933.25. Skipping the pipe on that side requires
X915.9375 or less, at least 17.3125 pixels farther west. From an
east miss at X957, even an immediate running cap gives X824.5
or X827 on 7710. The mouth needs X812.9375 or less. Neither side
qualifies for a new replay. These bounds cover the uninterrupted
fall from the two measured run-off phases. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E229-four-two-skip-right-pipe/descent.py \
  | diff -u experiments/E229-four-two-skip-right-pipe/evidence.json -
```
