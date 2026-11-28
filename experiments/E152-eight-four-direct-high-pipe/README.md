# E152 · Jump directly between the high and plant pipes in 8-4

R000 enters the raised pipe on 16184, starts the fish room
on 16354 and finishes with 17,868 displayed frames. A new
route needs a correct latch by 16183 and a verified full
finish and ending.

At 15971 the verified E088 movie is on the first high pipe
at X1941.0625/Y128, moving right at raw 40. E088's follow-up
changes takeoffs on 15972–15978 and lands on the lower floor
before the later plant pipe. E089's earliest approach from
that lower floor lands beyond the plant at X2133.5625/Y144
on 16048. A direct jump from the high pipe's eastern end can
reach the same plant pipe from above. The 15987 running jump
after X1978.5625, holding A for 32 updates, projects a
Y144 support at X2131.0625 on 16047. The plant's actual
hitbox and the landing order must be observed.

Use the original-start E088 `early-next-pipe-takeoff.fm2`
through 15971. Use Right+B except for one preparation on
the update before takeoff, selecting Right+B, Left+B,
Left+Right+B or B alone. Launch with Right+B+A on
15981–15988 and hold A for 26–34 updates. Use Right+B
through 16058. The 288 changed inputs and one control
preserve original commands and controller 2. Record accepted
takeoff, the live plant, and the first real pipe support.

A distinct supported pose can earn a fresh jump toward the
decorative pipe. Only an earlier actual raised-pipe transition
can establish a speedup. Keep exhaustive trial data under
ignored `local/experiments/E152/`.

```sh
python3 experiments/E152-eight-four-direct-high-pipe/transfer.py
```

## Last supported takeoff and shorter approach

The original 288 schedules produce 18 pipe landings, all
west of the plant. The 15987 A32 plan follows the expected
arc until 16045. Mario is at X2126.0625/Y137 when the plant
at X2120/Y152 ends the run. An earlier descent can land
west of the plant, leaving a fresh jump available. A later
takeoff can raise Mario at the 16045 collision check, but
needs to stay at or west of X1980.9375 on the last pipe
support without falling below running speed.

Keep the same E088 prefix through 15971. For the later jump,
use a one-, two-, or three-update B-only or Left+B brake
beginning on 15975–15986, inclusive. Use Right+B otherwise.
Take off on 15988 or 15989 with A held for 30, 32 or 34
updates. Exclude brakes that overlap the takeoff. Compare
the shorter direct jump on 15985–15988, holding A for
16–25 updates. On its preceding update use Right+B,
Left+B or B alone. Use Right+B on all other rows through
16058. Score true high-pipe takeoff and the first plant-pipe
support while the room remains playable. Allow up to 552
changed schedules and one control, with the same input and
verification rules.

```sh
python3 experiments/E152-eight-four-direct-high-pipe/late.py
```

The late batch completes 546 changed schedules. It produces
126 late running takeoff markers and 42 west pipe supports.
No tested long jump lands safely on the east half. The
[long contact replay](candidates/long-contact.fm2) confirms
the original 16045 plant hit in pinned FCEUX. All 27 shared
full game RAM observations match.

## Continue from the earlier west lip

The shorter direct transfer reaches X2101.0625/Y144 at
raw 40 on 16035, matching the earliest existing west lip.
Three archived starts cover right-facing force 68 at that
position, left-facing force 252 at the same position, and
left-facing force 52 at X2101.0. Their approach has no
intervening Y176 floor landing. The actual moving direction
and force can carry through the next jump.

From each exact history, use Right+B to the fresh jump
on 16036–16039. Hold A for 1, 2, 4, 6, 8, 12, 16, 20, 25,
29 or 32 updates. During that hold compare Right+B+A to
A alone. Use Right+B after release. Preserve original
commands and controller 2. The 264 schedules and one
control run through 16132. Compare the first decorative
pipe support to E089's 16099 and the later floor to 16131.
A distinct movement state with a plausible earlier raised
pipe earns a separate continuation and timing measurement.

```sh
python3 experiments/E152-eight-four-direct-high-pipe/follow.py
```

## Tune the Paratroopa contact

The 264 first follow-ups produce no decorative-pipe support.
The 25-update A hold from the left-facing force-252 start
demotes a Paratroopa and carries raw 40 to the decorative
pipe. It is still at Y135 on 16098, then the right side
stops it at X2260.0625/Y137 on 16099. Y128–132 is the
ordinary landing band there.

Test all missing holds near that interaction. Use the same
three starting movies and Right+B+A on 16036–16039, held
23–31 updates, then Right+B. Also compare a one-update
Left+B pulse on 16049, 16054, 16059, 16064, 16069, 16073
or 16077, preserving A when held. A small X change can
change which enemy overlap supplies the bounce. The 864
histories and one control run through 16132, with the
same replay and scoring prerequisites.

```sh
python3 experiments/E152-eight-four-direct-high-pipe/bounce.py
```

## Verified outcome

The 864 tuned histories produce no decorative-pipe or
following early-floor support. The [selected bounce](candidates/plant-bounce.fm2)
demotes the second Paratroopa at X2231.0625/Y148 on 16087.
The bounce retains raw 40. On 16099 the side response stops
Mario at X2260.0625/Y137, five pixels below the landing band.
It is the highest result at the first usable horizontal
overlap in these batches. No schedule earns a raised-pipe
continuation.

Pinned FCEUX 2.8.0 matches all 28 shared full game RAM samples
for this bounce from power-on. The initial offscreen launch
timed out before observation. The completed replay uses the
same ROM and movie with the minimal Qt platform. The four
batches total 1,962 changed schedules. The direct west-lip
landing and Paratroopa contact are verified local results.
No earlier fish-room or finish timing was established.
[Compact evidence](evidence.json) pins all three selected
original-start replays.

```sh
cp experiments/E152-eight-four-direct-high-pipe/candidates/plant-bounce.fm2 local/experiments/E152/plant-bounce.fm2
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E152/plant-bounce.fm2 \
  --out local/experiments/E152/fceux-plant-bounce-repeat --start 16076 --end 16132
```
