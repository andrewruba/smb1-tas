# E427 · Check four frame-7577 roof jumps after a grounded brake

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch by 7710 can catch playable 8-1 on 7912.
E425 measures an A6 roof reland, and all its frame-7576 A32
descent states overlap earlier checks. Give Small Mario one
grounded Left+B update after that same reland, then compare four
ordinary jumps and the World 8 Down timing in stock single-player
NES Super Mario Bros.

## Fixed controller change

Use E425's pinned `left-a6.fm2` through 7575 at X829.5625/Y32
with raw and cached speed 40, force 76, leftward facing,
rightward motion, zero running timer and stored Y fraction 216.
Change only controller 1 on 7576 to Left+B. Doubled grounded
friction debits 416 from force 76. The predicted result is a
supported X831.9375/Y32 with raw and cached speed 38, force
172, the same facing and motion, and timer zero. The state
remains predicted until native and original-start replay agree.

That X is only two sixteenths below the cap line and spends
both on 7576. The old ground route therefore needs the exact
cap and force-76 left-facing state on 7575 that E425 shows
missing. An older west-facing hop landing directly on 7576 has
only one compatible source in the residual force class. Its
A2 launch on 7554 starts at force 4. A final airborne brake
to raw 38 and force 172 needs force 116 before that brake,
which takes 30 Right changes modulo 32 while only 22 earlier
air updates are available. The other cap-timed older west
launches for a direct 7576 reland are in the force class
divisible by eight. Reconstruct the older movement state at
the exact X and speed. The new starting state can still reach
an old state at the descent gate.

## Bounded comparison

1. Authenticate the pinned E425 movie, trace, original PRG0
   and E025 roof. Use one native Left+B variant with direct
   and restored controls under 8,000 native advances. Play
   that variant from the original start through 7576 in
   pinned FCEUX under 8,000 completed movie advances. Require
   agreeing full RAM on overlap and verify the supported
   position, full motion, side and vertical state. Verify that
   exactly the controller 1 row on 7576 changes. Preserve
   both opposing direction pairs, controller 2 and every FM2
   command. Report any mismatch and stop the second-jump
   comparison if the measured state cannot authenticate this
   starting pose.
2. Compare fresh running jumps on 7577 with A held for 29,
   30, 31, or 32 updates. Reuse one horizontal frontier through
   the latest gate with E374's necessary X/raw-speed relations.
   Verify the full vertical state and exact collision profile
   independently for each hold, including the two on 7632.
   Authenticate these archived E356 and E374 cells and
   reconstruct their old gate sets. For earlier E374 first
   hops, include all normal relands through 7576 from running
   takeoffs no later than 7556. Allow eight million relaxed
   and backward relation checks and 24 million represented
   moves for the older exact reconstruction.

   | Second A hold | First downward gate | E356 exact states | Additional E374 states |
   | ---: | ---: | ---: | ---: |
   | 29 | 7631 | 1,658 | 0 |
   | 30 | 7632 | 2,266 | 32 |
   | 31 | 7632 | 2,266 | 32 |
   | 32 | 7633 | 2,494 | 24 |

3. From the one verified starting pose, allow all distinct
   stock horizontal input effects while retaining the fixed
   launch and holds. Subtract prior states only at identical
   X, complete horizontal motion, frame, vertical state and
   fall collision profile. If an older reconstruction fails,
   leave the affected states un-subtracted and record the
   incomplete comparison. Score unmatched states through
   first right-pipe height using the verified E350 collision
   order and required X812.9375 by 7710. Allow eight million
   new represented moves, with 150,000 states per layer and
   120 seconds per exact pass. Label any lesser X obtained
   from a movement maximum as a grant.
4. A projected contender earns up to eight million predecessor
   checks and 45 seconds to recover real controller rows. Run
   at most four changed native schedules through 7935, each
   under 10,000 advances. Require actual camera X770 and warp
   control 6, the real World 8 Down request and latch by 7710,
   and earlier playable 8-1. Verify the playable split and
   calibrated displayed axe from the original start in pinned
   FCEUX before claiming a gain. Keep raw evidence under
   `local/experiments/E427/`.

This comparison fixes the E425 force-76 reland and the grounded
Left+B row. Other A6 preparation phases and other second launch
dates remain outside this pass.

## Pinned starting state

The [ground brake movie](candidates/left-ground-brake.fm2) changes
only controller 1 on 7576. The two native and original-start
FCEUX RAM samples match. Small Mario remains supported on 7576
at **X831.9375/Y32**, with raw and cached speed 38, leftward
facing, rightward motion, force 172, timer zero, stored Y
fraction 216 and clear side probes. The earlier comparison,
within the same four-cell position and speed bounds, reaches
only X831.875 with identical horizontal motion. The pinned
starting pose improves that maximum by 1/16 pixel.

## Exact overlap at the downward gates

The older reconstruction takes 8,637,594 movement checks and
reproduces all four E356 and E374 state counts. The new shared
horizontal pass takes 23,547 checks. Both A30 and A31 reach
their first downward sample on 7632, with different vertical
states. Each is compared to its own archived fall profile.

| A hold | Gate | Y / stored fraction | Admitted states | Exact archived overlap | New descent states |
| ---: | ---: | --- | ---: | ---: | ---: |
| 29 | 7631 | 34 / 120 | 763 | 763 | 0 |
| 30 | 7632 | 35 / 104 | 995 | 995 | 0 |
| 31 | 7632 | 32 / 128 | 995 | 995 | 0 |
| 32 | 7633 | 33 / 64 | 1,049 | 1,049 | 0 |

All bounds finish. The new starting movement state adds no
unmatched descent state at any of the four gates. No return
or timing trial qualifies. The verified World 8 latch remains
7711 and playable 8-1 remains 7933.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E427-four-two-7577-left-second-drop/brake_relay.py compare \
  | diff -u experiments/E427-four-two-7577-left-second-drop/evidence.json -
```
