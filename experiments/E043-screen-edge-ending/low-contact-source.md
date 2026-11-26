# E043 — Conditional low-contact ending assessment

This is a read-only source argument about transferring the published screen-edge
ending to a faster approach. **No low-contact inputs were generated or executed.**
It closes the simple substitution of an ordinary Y162–164 grab into the observed
camera setup, not every possible ending strategy.

The donor movie is by [Mars608 and HappyLee](https://tasvideos.org/10180S),
published as [6972M](https://tasvideos.org/6972M). Its reproduced walkathon mechanism
is not an NTSC-warps timing gain or a new-discovery claim. The original movie,
attribution and emulator-header discrepancy remain in `source/provenance.json`.

## Measured reference states

The unchanged original-start FCEUX donor replay in
`local/experiments/E043/fceux-donor-001/` records first 4-1 control at frame 5136,
flag contact at 7585, ending engine 5 at 7646, and correct underground 4-2 control
at 8642. The flag contact is X3593.5/Y44, camera 3351, moving direction 1 and
climb-side timer 24. The next slide update clears that timer. Mario eventually
stops at Y158; the flag reaches Y170 on frame 7645, enabling engine 5 on 7646.

Executed hooks on frame 7647 show the complete sequence: the climbing switch adds
14 px to X3607.5; offscreen bits are 255; the left-edge clamp places Mario at 3351.5.
Both foot probes read staircase tile 97 (`$61`) at RAM `$0661`/`$0662`; the saved
right-foot pointer is `$05d2 + $90 = $0662`. Player-Y has low nibble 14 and moving
direction 1. `ImpedePlayerMove` resets actual speed to 0, shifts left to 3350.5 and
clears collision bit 0. `PlayerEndLevel` increments StarFlagTask from 0 to 1;
ordinary object processing advances it to 2 by the after-frame sample.
This is a 62-frame grab-to-task2 interval, including the 61-frame slide/flag wait.
`evidence/fceux-verification.json` and its selected CSVs check the actual sequence.

The separately observed R000 trace in `local/experiments/E043/r000-001/trace.csv`
has its ordinary base clip at frame 5424: Y164, moving direction 2, raw/cache 0,
force 0, RunningSpeed 40 and climb-side timer 24. It settles to Y160 at 5425. Its
first +14 px climbing switch occurs at 5448; its second +4 px switch occurs at
5472. StarFlagTask 2 begins at 5550, 126 frames after the initial grab. These are actual R000 observations,
not a replay of R000 with the donor's camera.
The R000 trace SHA256 is
`e7dc33ffddd46b4a45094e26bce072643aa65cab527387668103de3a4d90ba90`.

## Why the simple low grab misses the donor's collision

Verified `prg.asm` distinguishes landing from impedance using the player's Y low
nibble. At 0–4, `LandPlyr` rounds Y down to a multiple of 16. At 5–15, the foot path
passes `Player_MovingDir` to `ImpedePlayerMove` instead.

An ordinary direct grab at Y162–164 enters engine 5 immediately, but its next
pole-base foot check lands at Y160. There was no engine 4 update to clear the climb
timer, so the first switch waits 24 frames. This is the ordering measured for
R000's Y164 case; the adjacent heights follow the same source branch.

Conditionally placing that Y160 switch at the donor's camera 3351 produces a left
clamp to 3351 plus the inherited position fraction. The donor's actual saved block
buffer contains `$61` at both feet in row 192 and both side probes in row 176.
Y160's nibble 0 therefore lands; the first, left-side probe uses collision counter 2.
At raw 0 it adds 1 px and clears bit 2, leaving collision 253. It does **not** clear
bit 0 or start StarFlagTask. Changing the incoming moving direction to 1 cannot
alter this landing-before-side-check branch.

After this hypothetical wrap, forced Right is grounded and walking-capped at raw 24
(1.5 px/frame): the 24-frame wait has expired the running timer, and automatic
control supplies no B. The ordinary loaded geometry has continuous staircase
bodies through X3471. At Y160, their left-side probes mask Left while positive
movement continues. After the staircase Mario falls to the lower floor; the next
right-side blocking tile at that height is the flag base, reached near pre-X3587.
Even ignoring acceleration, approximately 24 + 235/1.5 = 181 frames are needed from
grab to that later contact, already slower than R000's 126-frame ending. This is a
conditional geometry/speed bound for this unchanged post-wrap path, not a simulated
trajectory or a bound on other inputs before flag contact.

## Height and timer scope

| First grab height | Source consequence for this setup |
| --- | --- |
| An ordinary grab above Y160 in this setup | Forced sliding stops at Y158/159, depending on height parity; engine 4 waits for flag Y170. The donor's measured first grab is Y44. |
| Y160–161 | Settles at 160 and still waits for the flag; the later landing branch does not reproduce the donor's foot impedance. |
| Y162–164 | Skips the slide, settles at 160, and waits 24 frames for the switch; the wrapped landing clears only bit 2. |
| Y165–167 | The separately known full flagpole-glitch band: foot impedance can end the walk directly; a wrap is unnecessary. Its reachability is not established here. |

Before an ordinary first grab, `PlayerMovementSubs` resets the climb-side timer
to 24. Flag/ending control then overrides controller input. An engine 4 update with
no horizontal input clears the timer, but the useful Y158/159 state still waits
for the flag to descend. No independent fast timer preparation is demonstrated.

Source anchors: `prg.asm` 4354–4420 (automatic control and update order),
4735–4861 (climbing switch/timer), 4881–4908 (climbing vertical input),
5466–5507 (flag-to-ending gate), 11180–11240 (foot landing/impedance),
11547–11587 (directional correction), and 4654–4675 (ending collision-bit gate).
Source SHA256 `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`;
listing SHA256 `7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3`.
