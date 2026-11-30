# E389 · Check two westward stops at the second 4-2 strip

E311 takes the intended source pipe on 7161, the World 8 pipe on
7711 and starts playable 8-1 on 7933. This route needs X911.625, raw
speed +40 and at least 132 integer camera pixels on 6982 to test
source entry on 7160, World 8 on 7710 and playable 8-1 on 7912.

## Starting point and hypothesis

Use the pinned [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
at X810.5625/Y176, raw +40 and camera X698 on 6921. The pinned
[E346 west stop](../E346-four-two-second-strip-ascending-stop/candidates/west-stop.fm2)
reaches X851.9375/Y121 with camera X740 and raw zero on 6938.
[E382](../E382-four-two-second-strip-restart/README.md) required an
inward deep-foot response during the continuous hold.
[E383](../E383-four-two-separate-strip-holds/README.md) covers a
later reset after the first timer expires. Two westward corrections
within one hold may allow a running bridge without an inward foot.

With a favorable 456/256 restart, the first and second corrections
must be 11–14 updates apart. A second correction at camera X740
needs pre-correction X859.1875 or farther east. An initial read of
the verified dry arcs leaves two generously granted same-arc cases
to check, both with running A9 from 6928 and stops on 6938 and 6949.
Their preceding descending foot at 6946 restricts access to the
required X. An ordinary shallow landing could change the later
height without resetting the horizontal speed. Check whether it
allows a distinct departure and second stop within the same deadline.

## Bounded comparison

1. Verify the E130 and E346 original-start receipts, E382's dry
   profiles and E383's signed reset and recovery assumptions. Use
   the pinned terrain at X800–896 and extend the comparison east
   if a queried probe can reach another column. Check PRG0
   `ScrollHandler`, `DoFootCheck`, `LandPlyr`, `DoPlayerSideCheck`,
   `ImpedePlayerMove` and the ordinary dry jump recurrence. Use
   the observed pre-correction gap of 112 for unimpeded movement.
   Verify the 11–14 update bound from the last held position,
   both one-pixel west corrections and the raw +40 recovery loss.
   The second correction needs at least 22 updates of runway, so
   it can occur no later than 6960.
2. Use the 693 dated dry profiles from E382, fresh A on 6922–6928,
   and the verified running and walking classes. Grant cap movement
   before the initial ascending side stop and the best force phase
   after it. Compare every first-stop date, attainable pre-stop
   camera column, and second-stop gap of 11–14. Score second-stop
   pre-X against both the remaining camera hold and the remaining
   bridge pace. Allow a second right-side stop while rising or
   falling, and a deep-foot stop while falling. A dry branch
   without shallow support must avoid
   each earlier descending foot on the lower row. A valid shallow
   foot would change its arc, and a deep foot would introduce a
   third correction in probe order. At the last such foot sample,
   check the cutoff at X851.9375 and the actual number of remaining
   acceleration updates from the first reset. Grant all other
   intervening clearance when using this as a necessary test.
3. Separately allow a shallow Y112 re-land on the second strip, at
   every eligible date after the first stop. Keep raw speed and
   the timer when the foot snaps to the floor. While still standing,
   check which metatile the side probes sample. Bound both edges
   of an ordinary run-off from the verified foot offsets. Grant the
   first west departure raw zero with the best force phase and no
   delay to a later valid foot or side height. Check whether the
   remaining updates could reach the required pre-X. Also grant the
   earliest fresh A after shallow support and check every dry flight
   class, earliest side height and potential head contact until the
   second-stop deadline. A land or head hit admitted by the terrain
   must be modeled or left explicitly incomplete. Allow no actor
   displacement or extra horizontal reset. Cap the scalar comparison
   at 250,000 start/camera/date pairs and two million terrain or
   vertical checks.
4. A surviving joint projection earns a bounded local controller
   comparison. Retain up to three distinct measured or modeled
   launch and contact groups. Use the E130 original-start prefix
   and E346 controls. Vary one ground preparation, one short
   airborne steering pulse, and the independent support-departure
   input where applicable. Keep simultaneous directions, movie
   commands and controller 2. Limit this trial to 300 changed
   histories and 30,000 native advances through 6982. Pin up to two
   qualifying poses from power-on in FCEUX. Only an actual bridge
   pass earns the separate source-pipe timing continuation.

The comparison concerns exactly two westward corrections on the
second strip, with an optional ordinary Y112 support between them.
Different opening pace, additional horizontal resets and new actor
effects are separate cases. Save compact evidence under E389 and
bulk logs under ignored `local/experiments/E389/`.

## Results

The [compact evidence](evidence.json) covers all 693 dated profiles,
7,605 first-stop camera/date pairs and 30,745 vertical or terrain
checks. Gaps of 10 updates or fewer cannot build 132 camera pixels.
Gaps of 15 or more spend too much running pace. Each remaining
11–14 update case uses the ordinary gap of 112 before the first
correction and grants the full 456/256 restart afterward.

Without shallow support, the running A9 launch on 6928 gives the
two strongest groups. Their first stop on 6938 is at Y130, with
camera X739 or X740. Their second right-side probe on 6949 is at
Y133. The 6946 descending foot must miss the brick. At X852 or
farther east it would force an extra deep correction, regardless of
horizontal sign. Even after granting X851.9375 on 6946, the three
remaining stock acceleration updates reach pre-X855.375. The two
groups need X858.1875 or X859.1875.

On ordinary Y112 support, the side sample is at Y136 in an empty
row. To run off the east edge would take X909, beyond the entire
held X837–873 envelope. A west run-off needs X851.9375 or farther
west and carries nonpositive raw speed. The best shallow branch
grants support on 6942, departure on 6943, immediate collision
height and raw zero at departure. It reaches at most X855.25
before the second stop on 6950, **3.5 pixels short** of the joint
gate. All 105 class and A-hold choices from Y112 lack a head hit,
shallow return or Y117 sample in the 13 updates available to a
fresh jump. The loaded columns cover every queried probe.

No second stop qualifies for a controller replay or source-pipe
continuation. [Result row](results.csv)

```sh
python3 -B experiments/E389-four-two-two-west-strip-stops/west_pair.py \
  | diff -u experiments/E389-four-two-two-west-strip-stops/evidence.json -
```
