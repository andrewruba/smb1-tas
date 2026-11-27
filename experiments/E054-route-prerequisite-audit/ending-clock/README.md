# Ordinary ending-clock follow-up

**Decision: no new controller pilot is justified for pause/Start, ordinary audio
completion, or the same-frame star-timer order at the five retained R000
endings.** This is a bounded source/evidence rejection, not a universal claim
about all state-transition glitches. No new inputs or emulator runs occurred.
`check.py` reproduces the retained-state checks and the small source arithmetic;
`facts.json` pins the source/evidence, and `ending-gates.csv` records the gates.

## Actual timing gates

These are extracted from the original-start E025 R000 trace. The earlier deadline
is the latest six-tick timer write that could use the preceding interval tick,
assuming the same normal interval phase and no music/other delay.

| Level | Star2 / clock | Star4 timer write | Interval after frame | Star5 | Earlier Star4 deadline | Missing |
|---|---:|---:|---:|---:|---:|---:|
| 1-1 |1414 /370|1817|20|1943|1816|1|
| 4-1 |5550 /340|5923|12|6041|5914|9|
| 8-1 |10470 /200|10703|3|10812|10685|18|
| 8-2 |12476 /338|12847|2|12955|12828|19|
| 8-3 |14662 /244|14939|11|15056|14929|10|

All five satisfy Star3=Star2+clock+1, Star4=Star2+clock+33, and
Star5=Star4+interval+1+5×21. These observed comparisons do not promote an earlier
contact or a different timer phase into a section saving.

## Pause cannot separate conversion from the interval clock

NMI runs `SoundEngine`, reads controllers, and calls `PauseRoutine` before
checking the resulting pause bit (`prg.asm:115–121`). A paused update skips both
the complete timer loop and `FrameCounter` increment (122–141). The same bit
then skips the entire operation tree (186–189), including player movement,
`RunStarFlagObj`, clock-to-points conversion, star raising and the ending guard.
RNG continues at142–158; this is not full-state equivalence.

For an unchanged ordinary ending's geometry/object sequence, index updates by
the number of unpaused NMI/game updates. Inserting P paused real frames leaves
both the interval phase and ending task on their previous active-update indexes.
The timer write and its expiry therefore move P real frames later together.
There is no independent wall-clock21 grid that absorbs this delay. A pause at
Star5 likewise postpones `NextArea` and shifts the preserved interval clock;
it cannot use the unchanged next-loading bucket for free. Pausing during loading
tasks0–2 is unavailable (`PauseRoutine`,199–207).

This differs from the TimerControl/growth/injury cases: those can suppress the
NMI timer loop while other game dispatch still occurs. Their reachable setup,
engine restoration and timing costs are already treated in E053, and are not
reopened here. E048's tied warp entries also do not contradict this result:
they can change the last initialization frame without inserting a pause that
freezes the interval clock alongside it.

## Exact Start and sound edge cases

`ReadJoypads` suppresses held Start/Select edges (1873–1907). Pause sets timer43
and status bit7; the next43 calls decrement the timer and return before clearing
bit7. A Start-free call must then clear bit7, followed by a new Start call
(199–235). Earliest legal unpause is45 real frames after pause-on: the paused
frames are offsets0–44, and gameplay resumes on45. Arbitrary Start/Select
combinations do not skip the timer branch or bit7 guard.

The tiny independent source-state calculation grants a fresh Start edge on
every update and still cannot resume before45. Separately, replaying the handler
arithmetically against the existing52-frame E019 FCEUX trace matches all53
pause-status/timer pairs12190–12242. E019's52 paused samples match936 checked
values across18 gameplay/clock fields, including interval9 and frame counter94.
This rereads existing evidence; it is not a new pause trial.

There is one sound/game ordering distinction, but it has the wrong payoff.
Sound runs once on the pause-on update before Start freezes gameplay. The next
update consumes pause queue1 and enters its sound-pause branch. That branch does
not run `MusicHandler` or clear `EventMusicBuffer`
(`music-engine.asm:1–78`). On unpause, gameplay resumes immediately while the
queued unpause tone occupies42 subsequent sound calls; ordinary music resumes
at unpause+43. Under the stated no-other-queue source model, the one extra music
call on pause-on is outweighed by a42-call net music-progress deficit relative
to resumed gameplay. Offsets were calculated for45/52/172-frame pauses; audio
fields were not logged in the retained E019 trace, so this part is source-only.

Even if the pause-on sound call terminates the music, the game dispatch is
skipped on that same real frame. Without pausing, it would observe that same
termination immediately. Neither this edge nor unpause can make the ending
finish earlier in real frames. Pause does not silence music by clearing its
completion buffer. Square2 sound effects suppress register writes without
accelerating the note counter or terminator (691–746).

## Ordinary music is already noncritical

From the measured Y/ScrollLock transition, R000 queues ending music at
1354/5491/10409/12483/14588. Using the source-pinned324-update ending tune from
the E048 audit gives completion by1679/5816/10734/12808/14913. Those inferred
completion dates precede actual Star5 by264/225/78/147/143 frames. They are source
calculations anchored to observed queue-trigger conditions, not five new music
buffer measurements. Even a hypothetical free early music clear would not move
these existing timer-limited endings.

A post-flag Start is the only ordinary controller action here: flag slide and
end-level movement call `AutoControlPlayer`, overwriting the action/direction
byte (4354–4381,4631–4656). Select is handled for title setup, not as an ending
transition cancel. No controller-written faster music or timer branch is exposed
by these ordinary ending states.

## Same-frame task order supplies no hidden extra decrement

NMI decrements interval timers before `GameCoreRoutine` runs. PlayerEndLevel can
set StarTask1; the later single star-object dispatch runs it to task2 in that
update (4080–4099,4654–4679,9587–9618). Subsequent calls dispatch one task; the
jump table does not run the newly selected task again immediately. Ordinary
`RunGameTimer` also refuses engines below8 (5314–5320), so it cannot subtract a
second clock unit alongside engine5's conversion.

`DrawFlagSetTimer` writes6 after that update's NMI decrement has already happened
(9695–9701). Thus the1-1 write at1817 misses the tick that just occurred; it waits
until the next tick1838. Pressing Start on1817 skips the write as well as the
tick. Unpausing performs the same timer-before-object order, not an extra timer
pass. At expiry, `DelayToAreaEnd` tests the timer and music, then increments
StarTask5; the player's earlier dispatch cannot see that increment until the
next update (9704–9712,4677–4696). Pause cannot reverse this order.

One star dispatch per update is an explicit scope condition. E051's missing
pole flag/slot overwrite or an independently reachable duplicate-star writer
would change the state machine and require its own proof; neither is granted
by this timing argument.

## A distinct pending-audio condition, currently unconstructed

The unpause sound branch preserves `EventMusicQueue` as well as the buffer. If
end-level music is queued *during* that branch, its queue can be nonzero while
`EventMusicBuffer` is still zero. `DelayToAreaEnd` checks only the buffer. Thus a
late music queue, followed by timer expiry before MusicHandler resumes, could
advance StarTask5 before the pending tune starts. This is a conditional source
mechanism outside the ordinary already-playing-music argument above. It would
need the queue to occur within the remaining unpause-tone window (at most42
active updates), TimerControl0, an alive engine5 ending, and an expiry whose
avoided music wait repays every paused real frame. A zero buffer without a
pending queue already permits ordinary completion and needs no pause.

No inspected actual ending meets that prerequisite. R000's smallest measured
queue-to-expiry gap is403 updates (8-1). The executed E043 screen-wrap donor is
also insufficient: its music queue appears7759, the buffer starts7760, clears
8084, and the star timer expires8099. Its340-update queue-to-expiry gap is far
outside42; actual music slack is15. Pausing after that tune begins preserves
the nonzero buffer and can delay music further. Six selected donor states and
the full-trace hash are retained in `facts.json`.

This condition supplies a precise reopening test, not a reachable input setup
or authorization for another grid. No smallest meaningful pilot exists until
an actual affordable late-queue/near-expiry state is identified. It does not
establish a cheaper route to E051's still-unreached missing-flag ending.

## Reopening condition

No additional pause/music grid is recommended. Reopen only with a concrete
controller-reachable state that either runs a useful ending task while a
*different* timer is suppressed, changes the number/order of star dispatches,
changes the entrance/loading path, or repays all pause frames through a specific
RNG-dependent enemy interaction. The existing E019 cannon audit already measures
that narrow pause/RNG family and found its earliest real shot46 frames later.
This note does not generalize that result to every possible RNG route, abnormal
object state or CPU-overrun pattern. Existing powered and missing-flag leads
remain separate; the parked late4-2 family stays closed.
