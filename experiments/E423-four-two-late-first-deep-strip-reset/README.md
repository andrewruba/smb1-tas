# E423 · Check later first deep-foot holds at the second 4-2 strip

This experiment uses original single-player NES Super Mario Bros.,
ordinary FM2 controller inputs and read-only gameplay observations.
R000 finishes on displayed axe frame 17,868. E311 reaches the
correct source pipe on 7161, the World 8 pipe on 7711 and playable
8-1 on 7933. An improvement requires the correct source destination
47/0 by 7160, the World 8 pipe by 7710, playable 8-1 by 7912 and
a faster calibrated displayed axe from the original start.

## Starting state and hypothesis

Use the original-start [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
through 6921 at X810.5625/Y176, raw and cached speed 40, camera
X698 and side timer zero. E416 and E419 close the nine projected
first descending westward resets on 6938–6942 from this prefix.
E340 samples selected measured roots, and E389 starts its two-west
comparison on an ascending side probe. The later first deep-foot
dates remain a distinct opening. At X864.875, a reset on 6951 or
6952 can still project X916.25 or X913.75 on 6982 under E383's
favorable 456/256 restart. The same X on 6953 projects X911.25.
A later date alone cannot improve the camera offset on an unchanged
vertical arc. Look for a different approach to the brick, an extra
useful correction or an earlier lower-floor arrival relative to the
last reset.

Use E130's [thin-strip control](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
for the ordinary running A11 shape. It ends its hold at X876.75,
camera X745 and raw 24 on 6963. E163's pinned
[both-facing hold](../E163-four-two-second-strip-facing/candidates/both-facing-hold.fm2)
supplies a distinct late height example. It is X855.75/Y117,
raw zero and camera X744 on 6950. Nine inward corrections reach
X864.6875/Y133 on 6959. The hold reaches 132 camera pixels on
6974, while the 6982 pose reaches only X889.4375 at raw 29.
Even the favorable restart from that final reset is 15.5625
pixels short of the bridge position gate.
Use it as a descent and restart control. Establish first-reset
status independently before treating any archived state as eligible.

## Bounded comparison

1. Authenticate the original-start E130 and E163 FCEUX 2.8.0
   receipts, verified PRG0 and local terrain used by each probe.
   Confirm E383's restart envelope. From raw zero, even phase 255
   at 456/256 needs 22 updates to reach raw 40. The last useful
   reset on an ordinary dry route is therefore 6960. Just after
   the initial west correction, the favorable camera offset is
   at most 111.9375. The best 15-update restart adds 13.8125.
   During the first six updates from raw zero, dry movement and
   the real signed reset each permit at most one pixel of net
   eastward movement per update. A useful last reset thus needs
   at least seven intervening moves, placing the latest first
   reset on 6953. Report checks that depend on unloaded terrain,
   actors or a changed vertical contact separately.
2. Extend the E416 first-contact screen to 6943–6953, executing
   6943–6945 first. Cover fresh dry launches on 6922–6944, all
   three standard jump classes and continuous A holds through
   35 updates, at most 2,415 dated profiles before deduplication.
   The latest launch bound grants the full five-pixel rise on
   every update. Even then, reaching Y127 from Y176 takes at
   least ten updates. Require the first actual horizontal
   correction to be a westward deep X864-strip foot reset,
   on a falling Y117–127 sample with raw zero and timer 16
   afterward. End precontact branches at other resets, head
   hits, shallow upper support and actor interactions. Use the
   ordinary minimum unheld camera, real feet-before-side probe
   order, full corridor and metatile validation, signed raw
   changes up to two and at most one reset per update. Reuse
   the E416 controls. Keep A11 separately identified and record
   every projected different height and contact timing.
3. Carry a continuous hold through the last useful geometry.
   Apply ordered feet and sides and the actual direction at
   zero raw speed. Grant the upper 456/256 restart to screen
   both the held separation and the bridge pace. Account for
   remaining timer, latest final reset and time to reach raw
   40. A relaxed terminal after the reset deadline does not
   prove freedom from later mandatory contacts. Keep such a
   candidate conditional on exact carry. A bridge needs at
   least X911.625 at raw 40 and 132 integer camera pixels on
   6982. Cap the geometry at 40 million terrain/represented
   movement checks, 150,000 states per layer and 120 seconds.
   Partition by first contact date and preserve completed and
   interrupted groups explicitly.
4. Up to six distinct jointly viable groups earn exact carry
   after comparison with E163, E340 and the E416/E419 archive
   by full movement, vertical state, X, camera and date. Recover
   reachable prefixes with exact stock input transitions from
   the pinned state, or use a small native scout focused on the
   modeled opening. Stop a geometry when it cannot be matched
   under the planned cap. Score eligible carries with real dry
   probes and ordinary lower support, checking any new terrain
   and support date. Allow at most 18 million exact movements,
   160,000 states per layer and 120 seconds. Limit changed
   native histories through 6982 to 384 and 30,000 advances.
   Preserve both simultaneous direction pairs, controller 2
   and every FM2 command. Pin up to two useful new movies in
   original-start FCEUX. A verified 6982 joint pass alone
   earns a separately scoped source, World 8 and finish check.

This comparison stays within the first ordinary dry jump from the
fixed E130 floor, no prior horizontal reset and one uninterrupted
camera hold. Head-bump and shallow-reland openings remain separate.
Keep compact findings here and bulk observations under ignored
`local/experiments/E423/`.

## Results

The [geometry receipt](evidence.json) covers both date partitions
and all 2,277 deduplicated dry profiles. It finds 8,051 distinct
first stops in 12,862,518 terrain, approach and movement checks.
Peak width is 1,685. The comparison reaches no scope or budget cap.
The extended tile check agrees across 143 cells in six observations.

| First reset | 6943 | 6944 | 6945 | 6946 | 6947 | 6948 | 6949–6953 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Relaxed joint projections | 3 | 3 | 3 | 4 | 4 | 1 | 0 |

All 18 projections use the first Y118 descending sample of the
running A11 arc. The two closest-geometric camera-X745 groups on
6943 and 6944 project 133.6875 held pixels and X916.25 or X913.75
on 6982. Those values grant +2 raw units on each contact step and
456/256 for every update after the last reset.

The stock cache and facing rules tighten the camera bound for this
one remaining shape. The initial west reset gives at most 111.9375
pixels of separation and clears raw speed. It is followed by six
deep-foot heights, then two side-only heights. Any final reset
leaves at least 11 airborne movement updates before lower support.

| Last reset and contact history | Upper held separation |
| --- | ---: |
| West reset | 131.75 |
| East reset preserving a high stale speed cache | 127.75 |
| East reset with a low cache and at most seven east resets | 131.75 |
| Eight east resets with the more favorable facing | 131.875 |

A west final reset costs a pixel and leaves at most seven preceding
updates that can each add a pixel. A high cached speed can survive
to a final east reset only if friction has been skipped since the
first westward stop. Raw stays zero with remembered right motion
through the deep feet. At most the two later side-only samples can
then eject east. Any intervening friction leaves a cache below 25
because the maximum signed speed change from the first raw zero
is two units per update across the eight contact updates. From the
last raw zero, granting 416/256 for the airborne movement and
456/256 through the possible four floor updates adds at most
12.6875 pixels. With seven or fewer east resets, the eight contact
updates can add at most 7.125 pixels before that restart.

Eight east resets require a negative raw tick on the first inward
foot and leave Mario moving left after the last reset. The dry
running launch can preserve right or left facing from this flat
floor. Left+Right on the floor caps a positive approach at 24,
and regaining running speed there writes a cardinal facing. A
ground skid can briefly copy facing 3 to the moving-direction byte.
That branch first clears raw speed at cache below 11 and cannot
preserve a running cache through the simultaneous input. Facing
left gives at most 208/256 on the first free air step, followed by
416/256 for ten air steps and a generous 456/256 for four floor
steps. That adds 12 pixels. Facing right can use 416/256 to start
and then at most 208/256 while moving right in the air. Both stay
short of 132 even with force phase 255.

The tightened shape bound leaves no group eligible for exact
controller recovery or a new emulator replay. The best verified
World 8 pipe remains 7711. The conclusion applies to a first deep
west reset from the pinned floor and the planned continuous dry
hold. [Result rows](results.csv)

```sh
python3 -B experiments/E423-four-two-late-first-deep-strip-reset/late.py \
  | diff -u experiments/E423-four-two-late-first-deep-strip-reset/evidence.json -
```
