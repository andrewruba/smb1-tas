# E431 · Check the first shallow landing and return at the second 4-2 strip

This experiment uses original single-player NES Super Mario Bros.,
ordinary FM2 controller inputs and read-only gameplay observations.
R000 finishes on displayed axe frame 17,868. E311 reaches the
correct source pipe on 7161, the World 8 pipe on 7711 and playable
8-1 on 7933. The timing target is source destination 47/0 by 7160,
the World 8 pipe by 7710, playable 8-1 by 7912 and a faster
calibrated displayed axe from the original start.

## Starting state and hypothesis

Use E130's pinned [fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
after 6921 at X810.5625/Y176, raw and cached speed 40, camera X698
and side timer zero. E130's [fast far-floor movie](../E130-four-two-shelf-descent/candidates/fast-far-floor.fm2)
gives a measured first shallow landing on the X864 strip at
X855.5625/Y112 on 6939. It has raw 40, camera X743 and no side
hold. Its later running jump on 6960 clears the gap and reaches
X963.0625 at raw 40 on 6982 while keeping 112 camera pixels.
A west run-off and return or a fresh jump could change the first
deep-foot height. The branch needs both an actual new camera hold
and enough remaining pace to reach the earlier source pipe.

E389 allows shallow support after an ascending west stop in its
two-west-reset family. E399 and E403 cover underside contacts in
the first jump. E416, E419 and E423 end a first-jump comparison
at shallow support. Here Small Mario first lands on the X864 strip
with no earlier horizontal reset. The first launch uses a dry
arc from the pinned Y176 floor. Ordinary ground or airborne
movement and foreground contacts after support are in scope.
An alternate opening root, an earlier head-induced change of arc,
actor displacement and size changes are separate cases.

## Bounded comparison

1. Authenticate the two E130 original-start FCEUX 2.8.0 traces,
   source and ROM hashes. Check the last airborne 6920 update,
   first Y176 support on 6921, the measured 6939 top support and
   the fixed later jump. Check E423's verified block buffer and
   the X800 neighbor, the X864 strip and the flat Y176 floor.
   Read stock `CheckForJumping`, `PlayerBGCollision`,
   `LandPlyr`, `DoPlayerSideCheck`, `ImpedePlayerMove`, the dry
   gravity routine and `ScrollHandler`. Check the ordering that
   makes 6922 the earliest new A movement from the floor. Use the
   actual foot offsets and blank side row while standing at Y112.
2. Bound the earliest shallow support with two comparisons.
   For a descending sample within at most 17 fresh-jump updates,
   grant any acceleration between each dry class's rise and fall
   adders. To minimize displacement at nonnegative vertical speed,
   assign extra falling acceleration at the latest updates first.
   Record the minimum integer Y in each class. Independently
   enumerate the verified dry vertical profiles with ordinary
   signed velocity, zeroed fresh-jump fractions and actual
   shallow feet on Y112–116. Require enough X under the raw +40
   ceiling for the right foot to reach the X864 strip. Compare
   the resulting earliest date with the pinned 6939 landing.
3. Recompute the restart budget from E383 and E423. The fastest
   raw-zero recovery to +40 takes 22 updates, so a new last reset
   must occur by 6960. From the ordinary unheld camera gap, a
   first west reset must precede the last by at least seven
   moves. A first east reset must precede it by at least five.
   Check both signed corrections and the raw-zero integer camera
   arithmetic. Use these requirements to compare three exits.

   - An east run-off first clears solid support at integer X909.
     Compare that edge with the absolute X cap on 6960.
   - A no-A west run-off leaves from X851.9375 or earlier. Grant
     departure on the update after the first support, any retained
     Y dummy, immediate stock maximum fall force and the largest
     dry return step. Identify the first deep Y117–127 probe and
     the largest pre- and post-correction X. Allow another shallow
     support to start a later departure. Check any earlier legal
     side sample in probe order. Score the required contact chain
     and final restart against X911.625/raw40 and 132 integer
     camera pixels on 6982.
   - A fresh A after the shallow landing may start on the next
     update. Grant the weaker initial rise and largest dry fall
     coefficient together to bound the first descent to Y117 or
     a useful side height. Check a westward detour to the X800
     formation with the most favorable vertical phase and stock
     box placements. A boost from hitting its underside must
     leave enough movement back to the second strip by 6960.
     A horizontal reset there must leave enough absolute running
     pace by 6982, even when giving the farthest legal one-pixel
     correction and subsequent movement.

   Allow at most 200,000 scalar, terrain and archived observation
   checks for this necessary screen. Record assumptions and any
   uncovered placement or contact separately. Compare all motion
   envelopes under the ordinary filters with simultaneous opposite
   directions available.
4. A joint projection earns a bounded exact contact and input
   comparison from the original E130 prefix. Compare up to four
   distinct launch, support or departure groups with complete
   movement and collision state. Allow six million exact checks,
   150,000 states per layer and 90 seconds. If a real stock build
   survives the exact bound, allow at most 96 changed histories and
   20,000 advances through 6982 with a restored comparison.
   Preserve both simultaneous direction pairs, controller 2 and each
   FM2 command. Pin up to two qualifying movies from the original
   start in FCEUX. A real bridge pass earns the separate source
   pipe and World 8 timing comparison. Keep bulk experiments under
   ignored `local/experiments/E431/`.

## Results

The [compact receipt](evidence.json) completes 35,501 checks and
authenticates both E130 controls. All 143 checked terrain cells
agree at the four measured upper-route dates. In E130 the first
fresh A occurs on 6922. The preceding 6921 update begins airborne,
so its ordinary jump check occurs before Y176 support is installed.

The favorable apex calculation gives integer Y117, Y130 and Y129
as the smallest descending heights in the running, medium and slow
classes through 17 fresh-jump moves. Those bounds exclude a
shallow Y112–116 sample by 6938. The independent stock recurrence
finds one candidate through 6939, a running 6922 jump with 12 A
updates. Its 6939 foot probes at Y116 and snaps to the measured
Y112 support. A normal first reset needs 22 further updates to
regain raw +40. With no earlier camera hold, the 132-pixel gate
requires at least seven updates between a first west reset and
the last reset, or at least five after a first east reset. The
latest first resets are 6953 west and 6955 east.

| Exit after the first shallow landing | Best necessary bound |
| --- | --- |
| East run-off | X908.0625 on 6960, before the X909 support edge |
| West run-off and return | First deep foot no earlier than 6945, X909.3125 at raw +40 on 6982 |
| Fresh A | First Y117 probe on 6956 or later |
| X800 neighbor head contact | First possible head on 6951, return at most X847.4375 on 6960 |
| X800 neighbor horizontal reset | Earliest reset on 6948, X911.4375 on 6982 |

A west ground departure can start on 6940, with the first fall
update on 6941. Four falling updates gain at most four integer
pixels, even with Y dummy 255. The fifth can reach the deep foot.
While Y is still in the shallow band, entering the brick foot
range restores Y112 support and restarts the departure timing.
The first deep re-entry therefore begins from X851.9375 or west.
One capped step reaches at most X854.4375, then the positive
movement forces a west correction to at most X853.4375. The
required seven intervening moves cost at least 10.5 pixels against
cap running, and the last raw-zero restart costs another 26.125.
The west return is **2.3125 pixels short** of the 6982 position
gate. A side sample requires Y120 and opens even later.

A fresh jump leaves its vertical fraction at zero and cannot reach
Y117 in 16 moves even when combining the weakest stock rise with
the strongest stock fall. A head at the neighboring strip needs
X823.9375 or farther west. The first possible contact and the
remaining cap cannot then reach even the western X851 side probe
of the second strip by 6960. The neighboring strip's closer side
still costs a raw-zero restart. Granting one-pixel moves on its
first three updates and full cap after them leaves **3/16 pixel**
to the 6982 position gate.

No branch earns a changed controller comparison or emulator replay.
The verified World 8 pipe stays on 7711. The result covers the
ordinary dry shallow landing and return from the pinned E130
floor. [Result rows](results.csv)

```sh
python3 -B experiments/E431-four-two-first-shallow-strip-return/bounds.py \
  | diff -u experiments/E431-four-two-first-shallow-strip-return/evidence.json -
```
