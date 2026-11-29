# E286 · Retune the first airborne recovery of the 4-2 clip

The correct E122 source latch on 7161 reaches the World 8 pipe on 7711
and playable 8-1 on 7933. The early E260 latch on 7160 carries one
saved scroll pixel during pipe travel and changes destination. The
ordinary earlier source target needs X564.125 with at least 132
integer camera pixels on 6843 before a zero-scroll 7160 latch can
qualify. The intended room, playable 8-1 and the displayed axe verify
any timing gain against R000.

## Starting states and hypothesis

Use the exact E236 remake and the pinned E265 wider exit through 6798.
Both movies start the first jump off the deep clip on 6798. The remake
has X480.6875/Y124, raw speed 2, camera 361, facing 3, moving right
and Left blocked. The wider entry makes a second eastward correction
and retains more camera separation later.

The remake holds A for one update. It stops reporting a blocking
side on 6800, reaches raw speed 24 on 6812 and lands at X496/Y112 on
6814, the first update with the right foothold. The side timer runs
out just before that contact. During the rise, A can delay the
transition to the faster falling force, and effective steer can keep
or spend an eastward correction near the wall. Near the shelf, neutral
input can preserve horizontal force while speed is capped. Test
whether jointly changing these airborne inputs alters the first
support or carries more usable pace through the camera hold. The
relevant game routines are JumpSwimSub, LRAir, X_Physics and
ScrollHandler in the verified PRG0 source.

E265 varies directions through 6798 with the inherited A timing.
E242 changes the early steering with A held for one or two updates.
E255's isolated pulse after launch uses different clip roots. This
comparison keeps the two exact 6798 states and changes multiple
airborne steering updates with A holds up to 12.

## Bounded input comparison

For each start, hold the original fresh A for a total of 1–12 updates.
For each hold, independently choose B-only, Left+B, Right+B or
Left+Right+B on 6799, 6800 and 6801. Separately for each hold, choose
the same four masks on each adjacent pair starting at 6811, 6812 and
6813. The two groups inherit the parent's remaining steering, both
controller ports' remaining bits, movie commands, and the full suffix
after these edits. This is at most 1,344 distinct histories per root
before deduplication, including the parent.

Use the checked E265 pinned FCEUX worker to play each parent from
power-on, save its exact 6798 state and restore it for each movie.
E279's native replay does not sync on the public remake title input.
Match both unchanged controls to pinned original-start RAM at every
available archived frame. Record live state, first Y112 shelf support,
speed and force, and position and separation at 6843. Limit the
comparison to two batches and at most 121,140 branch advances across
both. If a changed actual support can improve 6843 under the E200
ordinary movement relaxation, screen it within two million modeled
steps. Independently play the strongest changed history from power-on.
A qualifying pace earns a separate earlier source and split trial.
Bulk traces remain under ignored local/experiments/E286.
