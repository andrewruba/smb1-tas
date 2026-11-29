# E329 · Check the west-camera foot-to-side handoff in 4-2

E311's correct source entry on 7161 takes the World 8 pipe on
7711. The earlier timer gate needs the World 8 pipe by 7710.
A source approach from the X800 strip first needs 132 integer
camera pixels and X911.625 on 6982. Any candidate ultimately
needs the correct next playable section and the calibrated axe.

## Exact controls and hypothesis

E179 keeps camera X680 but reaches only X797.8125 on the last
deep foot update, 6920. The next upper-side probe needs integer
X798. E220 reaches that probe from camera X681 and ends the hold
at X812.6875 on 6938, 5/16 pixel short at that camera. An extra
deep foot sample could carry the X680 line into the side hold.
Use the pinned E179 and E218 controls and the actual loaded terrain
around X736–831. Read `JumpSwimSub`, `MovePlayerVertically`,
`DoFootCheck` and `ImpedePlayerMove` before scoring a handoff.

## Bounded source screen

Verify the stock running jump recurrence against the original-start
E179 west-camera and E218 west-hold traces on every common airborne
update before lower support. Use the observed X748.0625/Y112 at
6896 with raw 40 as the approach origin. Compare takeoff dates
6897–6902 and all distinct running vertical paths from continuous
A holds of 1–32 updates. A release selects the falling force for
the rest of the jump. Contact with the preceding ceiling, other
grounding, and walking-class launches fall outside this screen.

Before first contact, allow any nonnegative horizontal increment
up to 40 sixteenths every update. Grant all possible grounded
launch positions under the running-speed ceiling, with the real
X768 edge and Y112 ground. Reject a solid head, side or ordinary
foot sample before a first deep descending foot on the X800 row.
Before the first collision, the observed cap line carries 112 integer
camera pixels, and the 4-2 scroll routine cannot raise this offset
when it starts there and moves freely. Grant the most favorable
fraction that keeps first-contact camera X680 or farther west.

At the first deep foot grant the ordinary incoming one-pixel west
correction. Grant a raw −1 step before the first positive correction,
then one full pixel east for each eligible foot check. Keep the camera
fixed. A handoff succeeds when the former foot band ends, Y is 64–71,
and the left probe can sample the same upper row at integer X798 or
farther east. Stop a handoff when that first side check instead hits
the right face or the foot no longer overlaps. Score the latest such
possible first-side update at or before 6923, in time for the verified
E220 recovery comparison. Use at most 250,000 distinct geometry
states and six million relaxed transition attempts. Explicitly report
effects of generous horizontal credits and any outside geometry.

If any profile passes, test up to one distinct new launch date and
A hold using E179's verified early-shelf movie. Compare starts with
Right+B or Left+B preparation and an independent one- through
five-update Left+B brake beginning one through eight updates after
launch, then Right+B or B alone until the first predicted contact.
Use the next Left+B update followed by B to mirror the measured
inward correction. Stop on the first expected upper-side response
or 6923 at the latest. Use at most 160 native histories and 15,000
native advances. Pin any actual handoff from power-on in FCEUX.
Any true X680 handoff earns a separately defined recovery and timing
test. Keep raw observations under `local/experiments/E329/`.
