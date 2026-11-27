# Powered size: geometry differences and current phase-payoff bound

Source and retained-state audit only: **zero new input histories, zero emulator
updates, no RAM/state changes**. The actual acquisition run was performed by
the parent agent under E053; this note only reads that completed evidence.
`audit.py` checks fifteen source/evidence hashes, extracts21 existing E046 RAM
states and inventories332 loaded8-4 terrain columns. `facts.json` retains the
measurements and arithmetic. Source references below use the verified local
`external/smb1-disassembly/src/prg.asm`.

## Distinct geometry, without an established faster route

The background probe arrays (`12295–12308`) and size dispatch (`11131–11151`)
give these exact offsets from Mario's position:

| Pose | Head | Feet | Upper sides | Lower sides |
| --- | --- | --- | --- | --- |
| Small or big+crouched | X+8/Y+18 | X+3/+12,Y+32 | X+2/+13,Y+24 | X+2/+13,Y+24 |
| Big, dry land | X+8/Y+4 | same | X+2/+13,Y+8 | same |
| Big, swimming | X+8/Y+2 | same | X+2/+13,Y+8 | same |

Crouching is set from Down while grounded and retained during airborne updates
(`4702–4712`). Releasing Down alone does not uncrouch in midair. Grounded
Down+horizontal input is filtered before this dispatch (`4379–4390`). Jump
physics are shared; the direct PlayerSize check at `4984–4989` chooses the sound.
Ordinary growth changes size/animation, not X or Y (`4548–4582`).

The **enemy bounding box** differs horizontally as well (`4391–4403`,
`12026–12029`), unlike the background probes:

- small: `[X+3,Y+20,X+13,Y+32]`;
- big standing/jumping: `[X+2,Y+8,X+14,Y+32]`;
- big crouched: `[X+2,Y+20,X+14,Y+32]`.

Thus crouching retains one extra horizontal pixel on each side. This is a
concrete new contact state worth retaining after affordable acquisition; it is
not a measured earlier stomp or saving.

The E046 retained baseline at16069 has player box `[115,194,125,206]` and slot0
paratroopa box `[122,181,134,193]`. Small Mario misses vertically by one pixel.
Granting the otherwise-identical big pose gives `[114,182,126,206]`, which
would overlap. With positive vertical speed, the collision path selects a stomp
(`10555–10560`, `10623–10631`). This is a **source prediction**, not a powered
replay. Its low Y174 bounce is not a high-pipe payoff. At the preceding even
collision update16067, even the widened right edge126 remains two pixels short
of the enemy's left edge128. Frame16068 has odd internal counter15 and is skipped
by the ordinary enemy collision parity gate. Size alone therefore does not
advance that archived contact before16069. Changed enemy or counter phase needs
its own actual powered observation.

The raised-pipe foot/lower-side obstacle remains. Big Mario cannot land on the
Y96 pipe top from a foot pose that fails for small Mario, nor enter with a
smaller X threshold. The lower-right side still samples Y+24. The upper shaft
probe also deliberately skips climbable tiles, so E047's rejected early flag
grab is not revived. See E049's damage audit and E033's entrance prerequisites.

All332 loaded8-4 columns contain castle/pipe/lava/axe tiles, with one hidden coin
block atX2400/Y144. There are no ordinary breakable brick rows in those observed
sections. Castle tile62 is solid against head collision (solid threshold61 for
that metatile range). The hidden5f block is deliberately ignored by side and
foot checks (`11461–11466`) until activated; it is an unbreakable coin block for
both sizes, so head contact zeroes vertical speed rather than shattering it
(`6149–6181`, `6256–6297`). No reachable faster activated-block foothold was
established here. Distinct altered contacts are not globally excluded.

The axe is recognized only in the downward/nonnegative-speed foot path
(`11208–11214`), whose X+3/+12 and Y+32 offsets are shared. Size does not lower
the final axe's X threshold. Ordinary horizontal physics/caps are also shared.
Consequently no direct large-size route payoff to the final finish is justified
by this audit alone.

## The59-update freeze changes phase but also the clock

NMI skips frame/interval timer decrement while TimerControl remains nonzero,
but still increments FrameCounter and updates RNG (`117–155`). A completed
ordinary growth suppresses59 timer updates (`4548–4558`). This can change an
ending interval phase if the real waiting is absorbed elsewhere; it is not free
run time by itself.

The actual E053 catch-11636 acquires at11651 and completes growth at11710, with
interval1 preserved. The current endpoint11730 is powered engine8 at
X1608.8125/Y159, raw horizontal speed5, interval2. That endpoint, rather than
an assumed free mushroom, is the basis of the following bound.

With only that one59-update freeze and otherwise ordinary clock servicing,
the near-baseline flag clocks are:

| Flag-contact frame | Conditional displayed clock |
| --- | ---: |
|12431–12454|342|
|12455–12478|341, one firework|
|12479–12502|340|

The upper340 endpoint is from the same24-update schedule; `facts.json` retains
the enumerated portion through12499. The one-frame boundary accounts for player
flag handling before RunGameTimer: on the flag frame, engine<8 prevents that
frame's pending game-clock decrement (`4080–4119`, `5314–5347`). Retained R000
clock decrements occur at12371→342,12395→341,12419→340. This conditional schedule
must be rechecked if a later route adds another freeze, death, offscreen clock
pause or other timer writer.

A single firework must **not** automatically be charged32 frames. Its counter
is decremented on object allocation (`7639–7644`), and the star advances once
that counter is zero; it does not wait for the explosion to finish
(`9656–9670`, `9694–9706`). Exact extra delay depends on frenzy timer and free
slots. The bound below grants the one-firework cost away entirely.

## Scoped rejection of the current11730 recovery state

The pole's column isX3456. A right-side probe X+13 must sample that column and
HandleClimbing requires the **player's own** low X nibble6–9 (`11371–11384`,
`12324–12363`). The left approach therefore first permits pre-snap integer
X3446–3449; the other-side band is3462–3465. The later snap to pole−7 is not a
free approach position. Big/crouched Mario uses the same probe X offsets.

Grant the current raw5 state an impossible best acceleration: +2 raw units
**every** update, immediate access to run cap40, no obstacles, no setup/recovery
losses. This is generous because FrictionData's maximum doubled value is
456/256<2 (`4875–4876`, `5035–5052`, `5091–5141`). Ordinary horizontal motion
adds raw speed/16 (`6487–6537`). Exclude new position/speed writers.

The first17 updates lose `(33+31+...+1)/16 = 18.0625px` relative to instant2.5.
Thus at11730+742=12472, the optimistic X is3445.75—still0.25px short. The first
possible contact is **12473**, at optimistic X3448.25. Even instant cap from
11730 would only reach contact12465, already past the clean342 window.

At12473, the conditional clock is341. Grant immediate Bill/no-walk countdown,
ordinary loaded starY144, and **zero** firework delay. Ordinary task sequencing
still gives task4 no earlier than `12473 + 341 + 34 = 12848`. The59-freeze interval
ticks near this event are12825,12846,12867. The interval decrement occurs in NMI
before the star sets its timer, so task4 must exist before12846 to use that tick.
Even the generous12848 bound misses it. The next possible first timer tick is
12867,17 later than R000's12850. A later clean340 contact≥12479 gives task4≥12853
and cannot repair that miss. The ordinary subsequent section cannot be earlier
under these assumptions; no full continuation time is claimed.

This closes the **exact11730 endpoint's ordinary movement/phase-only payoff**,
not the acquisition family or powered-state research. A different post-growth
escape can reopen it: with the same raw5 and granting zero firework delay, a
contact≤12470 needs X≥1614.0625 at11730, only5.25px ahead of the current state.
With one extra firework update, that threshold becomes1616.5625. Those are
necessary optimistic prerequisites, not reachable-controller predictions.
A genuinely different position writer, star sequence or later geometry payoff
would require a separate source-supported gate and actual continuation evidence.
