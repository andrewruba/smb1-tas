# E043 — Scoped cost of the ordinary screen-edge transfer

This is a source-derived lower bound, checked against saved observations. It is
not a replay of an optimal route, an exhaustive input search, or a game-wide
optimality claim. No controller trials were added to establish it.

Within the scope below, even granting ideal contacts and recovery, the earliest
flag contact is **5487** and the earliest ordinary high-grab ending reaches
StarFlagTask4 at **5920**. The earlier interval boundary requires task4 by **5914**.
The optimistic bound misses that gate by six frames, so more recovery variants
for the ordinary running-pipe transfer cannot reach the intended improvement.

## Scope and observations

Start from R000’s actual 4-1 control: frame3981, X40, positional fraction0, raw
horizontal speed0, camera0, small Mario. Keep its original startup/interval phase.
Allow arbitrary controller masks, including opposite directions, arbitrary useful
terrain/support, ideal facing and friction, and any ordinary side/foot correction.
Grant recovery opportunities without charging their geometric difficulty.

The bound applies to the same area with ordinary raw speed in[-40,40], no pause,
normal timer countdown, no powerup/injury, no altered room/load, and no additional
position or camera writer before the flag. In particular, no vine/climbing switch,
platform transport, whirlpool, loopback, early scroll lock or offscreen-clamp
shortcut is included. Ordinary enemy bounces that change only vertical motion do
not invalidate it. The original 4-1 terrain/enemy data and observed R000 route have
no platform/vine transport; the earliest above-floor solid is the pipe at X336.

The target is the donor-style **high grab**: a flag contact followed by the ordinary
flag descent, rightward climbing switch and wrapped foot collision. The separate
[low-contact assessment](low-contact-source.md) explains why simply substituting
Y162–164 does not produce the donor’s ending. The Y165–167 full-flagpole-glitch band,
other ending predicates, powerup/injury routes and other position writers remain
outside this bound.

## Why offset-building motion has limited progress

The verified source orders an ordinary update as movement, scrolling, then
background collision (`prg.asm`4357–4420). NMI decrements frame timers first
(117–141). An actual `ImpedePlayerMove` ejection writes raw X speed0 and side timer16
(11547–11589); absent another reset, the following **15** movement updates see a
nonzero timer at `ScrollHandler`(4165–4244). The sixteenth sees0.

A +1 correction requires actual raw speed<=0. It cannot add a free pixel after
2.5px of forward movement. A skipped impedance branch only changes collision bits;
it supplies neither a correction nor a timer reset. There is at most one actual
background correction per ordinary player update: the invalid-foot path tail-jumps
to impedance, while the side path returns after its first occupied probe
(11180–11335). A head collision can also occur, but does not supply an extra X push.

Maximum ordinary friction is456/256 raw speed units per update, strictly below2
(4870–5048). Generously allow a full2 instead, plus cap40, free facing and unrestricted
support. After any raw-zero reset, update i has forward speed at most2i/16 px.
A block of k<=15 timer-live motion updates therefore has displacement at most

`D(k) <= (1+2+...+k)/8 = k(k+1)/16 <= k`.

Partition repeated contacts into disjoint motion blocks, restarting after each
raw-zero reset. A negative correction can only reduce a block’s displacement.
Split immediately before a +1 correction and charge that correction as its own
frame: its pre-correction movement is nonpositive, so its complete displacement
is<=1. Equivalently, a k-update block ending in +1 satisfies
`D <= (k-1)k/16 + 1 <= k`. An isolated negative correction outside a timer-live block
may be granted ordinary2.5px movement, ignoring its actual loss. This is deliberately
generous. Repeated resets are handled by the partition, not by assuming that every
lock runs for exactly15 updates.

Thus **charged blocks average at most1px per frame**; individual acceleration
updates inside a block can exceed1px. Their combined real displacement is at most
the total number n of charged frames. Everything else is generously allowed2.5px
per frame, so those frames cost at least1.5n world pixels of progress.

## Camera integers and the initial acceleration cost

Use integer separation `K = floor(X) - camera`, not the cached byte or a sum of
rounded speeds. While locked, camera does not move. A block with real displacement
D<=k, starting with any positional fraction q in[0,1), advances integer X by
`floor(q+D)<=k`. Fractional carries cannot generate an extra integer pixel per block.
A +1 correction outside such a block has nonpositive pre-movement and no positive
scroll, so the same one-frame bound applies.

Without corrections/locks, ordinary camera tracking reaches integer separation112:
under80 it is stationary; from80 through111 it advances by the integer motion
minus at most1; at112 or higher it follows the entire integer motion. On ordinary
non-injured frames, `GameEngine` recomputes relative X after collisions
(4099–4102), and `RenderPlayerSub` refreshes `Player_Pos_ForScroll` before offscreen
sprite masking (13892–13897). There is no ordinary stale-cache accumulation.
Backward excursions do not raise the running maximum. Grant the more favorable
normal separation **113** to cover the boundary conservatively.

The flag at X3600 requires pre-grab integer X>=3590. Its ordinary grab placement is
3593 and the right switch adds14. To reach separation256, the camera must be<=3351;
therefore pre-grab K>=239. Starting from the generous free normal K113, at least
126 extra integer pixels must come from charged frames: n>=126. Their minimum
progress cost is **189px**, equivalent to75.6 full-speed frames.

Separately, the first20 movement updates after control cannot exceed raw
2,4,...,40 even with the generous acceleration envelope. They travel at most26.25px
instead of50, losing **23.75px** (9.5 full-speed frames). They finish at X66.25,
before the camera threshold80 and far before the first possible side-contact
geometry at336. This initial acceleration charge is disjoint from the offset
charge. The saved column observations show only floor at Y208/224 for X0–335.

The earliest possible number of movement updates to pre-grab X3590 is consequently

`ceil((3590 - 40 + 23.75 + 189) / 2.5) = 1506`.

The earliest input-frame contact is `3981 + 1506 = 5487`. This already grants
perfect geometry, every available acceleration carry, and no ordinary approach
or final alignment loss.

## Ending phase and the missed boundary

R000’s saved running-phase clock exactly follows400 minus one unit per24 updates
from3981 through5423. Flag handling precedes `RunGameTimer`, so contact on a clock
tick suppresses that tick. With unchanged phase, the fastest running clock at
contact C is `400 - floor((C-1-3981)/24)` while positive. At the optimistic earliest
C5487 it is338. Later contacts can have a lower clock; however **C+clock(C) is
nondecreasing**, so waiting cannot improve the lower bound below.

The ordinary high-grab flag begins at Y48 and moves down at most2px per update.
It needs61 movement updates to reach170, a subsequent update to enter engine5,
and the next update to execute `PlayerEndLevel`: task2 is no earlier than C+62
(3544–3567,4631–4647,5466–5507). This is exactly the unchanged donor’s observed
7585→7647 sequence. The ordinary countdown then needs clock+1 updates to task3,
and the standard star flag needs32 more to task4 (9623–9704). Grant no fireworks,
no delayed object spawn, no extra collision delay, and no music obstruction.

`task4 >= 5487 + 62 + 338 + 1 + 32 = 5920`.

R000 sets task4 at5923 after the5915 interval tick. Its six interval decrements are
5936,5957,5978,5999,6020,6041. To catch the prior boundary, task4 must be set by5914;
setting it on5915 is too late because NMI’s decrement comes first. Even the
optimistic5920 is six frames late. Earlier intervals are therefore also excluded
within this scope. A late music gate could only worsen this result.

## Limitations and reproduction

The15-update statement is intentionally not universal: injury engine10 can run
`PlayerCtrlRoutine` while `TimerControl`239..201 freezes the side timer
(4560–4568,10599–10605). Such a powered-up/injury route changes the assumptions
and requires its own setup/time analysis. Any different ending contact, transport,
room/load manipulation or startup phase likewise requires a separate argument.

Run `python3 experiments/E043-screen-edge-ending/offset_bound.py`. It reads pinned
source and saved traces, checks the clock and interval calibration, terrain and
baseline assumptions, and verifies the arithmetic in exact fractions. It does not
invoke an emulator, search controller inputs, or assert unobserved reachability.
`--write` regenerates only [compact audit evidence](evidence/offset-cost-bound.json).
