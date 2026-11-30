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
