# E317 · Vary jump release at the first 4-2 brick corner

The pinned E311 remake enters the correct source pipe on 7161 and
World 8 pipe on 7711. The goal is correct source entry on 7160,
World 8 entry on 7710 and actual playable 8-1 earlier than 7933.
The calibrated displayed axe and ending determine the run time.

## Starting state and hypothesis

Use E314's 64 measured E311 starts after 6770 at X433.0625/Y176,
running speed 40 and camera X321. E137 tested selected steering at
earlier launches, then fully varied horizontal inputs on the fixed
6773 eleven-update A profile. E308 gave A independent input but
retained at most 384 game states per layer. E314 exactly compared
all reachable starting remainders on the fixed 6773 profile. It
reached X473.6875 before the foot correction, camera X361.

Releasing A sooner changes which updates sample the underside of
the X448 brick and the side of the X480 bricks. A different arc
could avoid the early head or side stop, or change the date of the
first deep foot contact. The stock dry jump chooses the initial
speed and forces from the cached horizontal speed. After a rising
update uses falling gravity, another A press cannot restore the
original upward force. The source routines are `PlayerPhysicsSub`,
`JumpSwimSub`, `ImposeGravitySprObj` and `PlayerBGCollision`.

## Bounded comparison

Use the verified E314 native starts, E309 terrain and movement
recurrence, and E146 dry vertical gravity. Compare fresh A on
6771–6774 from each reachable running floor preparation
with cached and raw speeds both at least 25. Keep independent B
and directions on preceding grounded updates. Hold A for 1–20
updates. B stays held and Left, Right, both, or neither may vary
on every airborne update. Follow through 6790 or the first deep
foot contact, whichever comes first. Screen only uninterrupted
positive movement with camera at or west of X361. Stop a path at
a blocking head or right-side contact, or any other foot contact.
Treat X473.75 before the correction as the minimum contact to
investigate. Record earlier contact dates independently.

The 6774 launch specifically tests the first deep foot on 6790.
The open space between the last blocking side sample and that
foot can geometrically admit X473.75, but the later restart must
make up the lost update before the settled carry checkpoint.

First allow any forward displacement from zero to 40 sixteenths
on each air update, with the exact projected height and terrain
probes. Trace each allowed contact backward through the same
displacement allowance to keep positions that can still reach
it. Run the exact movement and camera recurrence on surviving
profiles, preserving every distinct pose that can complete that
relaxed contact. The unpruned 6773 eleven-A
control must reproduce E314's pinned parent and contact result.
Evaluate the remaining profiles in sequence, keeping at most
500,000 states in a single active layer and using at most 34 million
exact advances overall. The original cumulative layer limit stopped
before the early and late contacts could be compared in one pass.
Report any incomplete coverage if a limit is hit.

An earlier deep foot contact or one at X473.75 or farther with
camera up to X361 earns up to six original-start native checks.
Compare a contact-relative restart against the inherited timing.
For a one-update late foot, keep the shifted inward turn and omit
the grounded facing preparation in the faster restart. Independently
confirm up to two leading changed movies in pinned FCEUX. The
carry gate is X564.125 with at least 132 integer camera pixels and
raw speed 40 on 6843. A qualifying carry earns real source-pipe
and split timing. Keep generated trials and unselected evidence
under ignored `local/experiments/E317/`.
