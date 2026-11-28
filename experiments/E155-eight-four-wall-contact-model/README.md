# E155 · Combine measured 8-4 wall footholds with different steering

R000 enters the raised pipe on 16184, starts the fish room
on 16354 and finishes in 17,868 displayed frames. The pinned
original-start near miss reaches X2435.9375/Y64 with effective
Down on 16183. An earlier pipe needs X2436–2444 with both
mouth tiles under the feet, then playable fish-room control
on 16353. Any successful route needs a pinned original-start
replay to the displayed axe event and the full ending.

E119 and E129 test different steering on selected wall
footholds. E153 adds two distinct full-cache footholds,
including a right-facing position. Test all early steering
combinations on the measured foothold set. A release can
change when Mario clears the right side of the pipe and
when each jump lands. The side probe can still touch the
pipe at Y72 with integer X2419, and a correction clears raw
speed while retaining the acceleration remainder. Score the
actual contact sequence and the eventual Down position.

## Finite screen

Collect live 16163 Y96 supports from the pinned E129 near
miss and archived E081, E088, E102, E109 and E153 replays.
Use the exact measured positions, speed, acceleration phase,
cached speed, facing, movement and side bits. Each qualifying
start has fresh A available and cached speed of at least 25.
Keep one motion-equivalent representative after the fresh
jump resets the vertical bytes. No game state is edited.

Reuse E129's masked horizontal step and E125's vertical sum
and collision order. Use the loaded E025 geometry for columns
148–154 and the small-player probes from `BlockBufferCollision`.
Check the result against original-start E129, E119 and E153
observations before using it to rank new controller histories.

Press A on 16164 for one through six updates. Independently
test no direction, Left, Right or Left+Right on 16164–16169.
Afterward use Right while Mario is airborne. Use all ground
direction and B masks, plus Up and direction with grounded
Down, after the first Y64 support. On 16183 try Down, or try
Right+B+Down as well if still airborne. Motion-equivalent
states within the same frame are merged, and an optimistic
two raw speed units per remaining update prunes paths that
cannot reach the old near miss. Stop at 15 million modeled
advances or 350,000 retained states in a frame. A model
candidate must still latch in the real game from its exact
controller prefix. Keep raw output in ignored local storage.

```sh
python3 experiments/E155-eight-four-wall-contact-model/screen.py
```

## Vary steering after the side clears

The first pass matches all 80 original-start FCEUX updates
and retains 222 distinct foothold profiles. Its 222,303
modeled updates tie the old X2435.9375 Down position. This
pass used Right exclusively after 16169 while airborne.

From the same exact states, allow all independent airborne
directions through the last landing. The control can now
coast or move back after a repeated side contact, as well as
vary the speed and force of the first support. Check Down
on 16180–16183, retaining Right+B+Down as an alternative
while airborne. The same finite model limits apply. Select
real emulator trials only for newly modeled entry candidates.

```sh
python3 experiments/E155-eight-four-wall-contact-model/screen.py --vary-air
```

The second pass completes 247,848 modeled updates. No
measured foothold gains an earlier Down entry. The strongest
end position still ties the E129 miss.

## Check unmeasured phases at an ordinary first contact

To see whether preparing a different acceleration phase
could help this route, replace the observed initial phases
in the arithmetic only. Use every 1/16-pixel X from 2419 to
2421.3125. The first value is the right-foot threshold
after the one-pixel correction. The last grants the E129
ordinary upper bound on movement through the contact update.
Use speed zero, cache 40, rightward movement, the right
side bit cleared, and all three nonzero facing values. Use
both running-flag cases and every force divisible by four.
The ordinary friction values preserve that divisibility
from area initialization. The running timer has expired
on the last jump's normal approach.

These 14,592 hypothetical poses use the second pass's
controller inputs. The first combined run exceeded the state
limit on 16165 before scoring any entry. Use eight independent
partitions of up to five neighboring X values, each within
the original arithmetic limits. Keep every position and
phase in the definition. The arithmetic can identify a target
for a future approach if it passes the deadline. The starts
are hypothetical and never loaded into an emulator.

```sh
python3 experiments/E155-eight-four-wall-contact-model/screen.py --phase-bound
```

The eight partitions complete 11,506,542 modeled updates.
The best hypothetical phase matches the known contact at
X2419.1875, force 252, facing left and moving right. Down
still reaches X2435.9375/Y64 on 16183, exactly 1/16 pixel
short. No pose qualifies for a new original-start replay.

A different force or earlier steering at the same ordinary
16163 collision is insufficient within these bounds. An
earlier room arrival, different support geometry or new
position change is needed to reopen that route. The work
used archived FCEUX observations and local arithmetic,
with zero new gameplay trials. [Compact evidence](evidence.json)
