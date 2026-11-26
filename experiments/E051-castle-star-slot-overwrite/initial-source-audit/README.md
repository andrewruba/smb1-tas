# Timer transitions and the duplicate castle-star prerequisite

Read-only audit of the verified SMB1 source and retained R000 trace, 2026-11-26.
Zero new input histories, emulator launches, state writes or donor retrievals.
This is a search for a different transition mechanism, not another ordinary
movement or timer-phase grid. All line references below are to
`external/smb1-disassembly/src/prg.asm` unless another file is named.

## Result

The strongest distinct mechanism is **multiple live castle-star objects sharing
one ending task and game clock**. The handlers would process the shared clock
more than once per game update, and one star can consult its own zero interval
timer after another star advances the shared task to the waiting stage. That
can bypass the six-interval wait, subject to music completion. This is a code
consequence of a hypothetical two-star state, not a reachable setup or a newly
observed glitch.

The creation prerequisite is missing in the audited ordinary paths. Each area
has at most one eligible non-page-zero castle. Repeated parser passes consume
the castle length instead of repeating its star-creation length. The areas with
loop commands contain no castle-building objects. Ordinary room initialization
clears both object slots and the shared task. No finite controller experiment
is justified from the retained states yet.

## What two stars would actually change

`GameEngine` processes enemy slots 0 through 5 once each (4090–4097).
`RunEnemyObjectsCore` dispatches ID $31/49 to `RunStarFlagObj` (8037–8080).
This handler reads the global `StarFlagTaskControl` every time; it has no
once-per-frame guard (9587–9600).

- At task 2, `AwardGameTimerPoints` subtracts one from the shared displayed clock
  per call (9623–9656). Two live stars would normally subtract two per update.
  At zero, one can advance the shared task so a later slot runs the next task
  in the same update.
- At task 3, each star has its own Y. The first eligible star calls
  `DrawFlagSetTimer`, writes **its own** `EnemyIntervalTimer,x = 6`, then advances
  the **global** task to 4 (9695–9702).
- A later star now executes `DelayToAreaEnd` and reads its own timer
  (9705–9712). If that timer is zero and `EventMusicBuffer` is empty, it advances
  the global task to 5 without waiting for the first star's six ticks. If slot
  order is reversed, this can occur on the next update. A nonzero inherited
  timer or live music changes that payoff and must be observed.
- This does **not** automatically advance two levels. Task >=5 returns from
  each star handler. The player routine tests task 5 once on the next game
  update and initiates a single area change (4654–4699). Once mode task becomes
  0, the ordinary game loop stops dispatching the remaining gameplay work
  (4070–4090).

Thus the useful prerequisite is either two genuine live ID49 objects, or a
genuine re-creation of the active star in another zero-timer slot while task 4
survives. Merely editing RAM to manufacture that state would not establish it.

## Creation, re-parsing and slot constraints

`CastleObject` initializes length 4, uses the active length as its column
index, and creates the star only at length 2 with `CurrentPageLoc != 0`
(3277–3330). There is no existing-star or global-task guard. The absence of
such a guard is the reason the two-star consequence is worth recording.

The normal parser nevertheless gives one creation per castle record:

1. `ProcessAreaData` preserves the active object's record offset, dispatches
   it, reloads `ObjectOffset`, and decrements the active length before any
   behind-parser/backloading repeat (2825–2892, 2902–2907, 2978–3019).
   A repeated pass therefore sees the next length, not length 2 again.
2. `CastleObject` restores its area-object slot before the length test. Its
   subsequent `FindEmptyEnemySlot` changes X but does not rewrite the global
   `ObjectOffset`; the parser's explicit reload makes that slot change safe.
3. `AreaParserTaskHandler` schedules one core parse per metatile column, with
   `IncrementColumnPos` between the two columns of a set (2538–2582).
   Repeated render-half tasks draw graphics; they do not re-create objects.
4. Backloading skips older ordinary records. Upon reaching the target page it
   clears backloading and returns before starting that record; the ordinary
   column match then consumes the record once (2867–2892, 2978–3019).
   Starting on a later page does not relocate the page-zero castle to that page.
5. The only ordinary parser rewind is `ExecGameLoopback` (6762–6790). Its caller
   invokes `KillAllEnemies` (6830–6833), which clears **only slots 0–4**
   (9251–9259). A star in slot 5 could survive that clear. This exception is real,
   but the declared area data has no castle-plus-loop combination to use it.
6. `InitializeArea` clears the object arrays and `$0746` shared task through
   `InitializeMemory`, then all timers `$0780–$07a1` (2135–2145, 2254–2273).
   Ordinary pipe/vine/room transitions cannot carry a live star across that clear.

`FindEmptyEnemySlot` selects the first empty slot 0–4, otherwise returns slot 5
(3472–3483). Castle creation does not reject that fallback and does not clear an
old slot's interval timer. Occupying five slots can therefore affect which timer
is inherited, but **one star still writes 6 to its own timer before waiting**.
Slot pressure alone does not bypass the wait or duplicate the object.

The star handler itself has no offscreen-erasure call. Moving the camera away
does not reparse its consumed castle record or cause another spawn. Generic
`EraseEnemyObject` clears the ID, flag and interval timer together (8208–8218);
it does not create a replacement star. Enemy flags with their high bit set use
the linked-object branch that returns without executing the referenced object's
handler (6727–6751), so ordinary linked slots do not call one star twice.

## Static inventory and retained observations

The accompanying `evidence.json` contains all 34 declared area streams' castle
and loop records, all named timer references, source hashes and the retained
star count. This is a static record inventory, not a full parser/emulator model.

- Every area has at most one castle whose third column is on a nonzero page.
  Starting castle records are at X0, so their third columns remain on page 0
  and suppress star creation. No start castle straddles page 0 into page 1.
- Loop commands occur only in `L_CastleArea2`, `L_CastleArea5` and
  `L_CastleArea6`. Those three streams contain no `CastleObject` records.
- The 34 enemy streams contain 406 ordinary spawn records and no direct ID49
  spawn record. Destination and page-control records are excluded from that
  ordinary-record count. This does not cover an unshown misindexed data stream.
- Across all 17,868 saved R000 rows, the maximum simultaneously active ID49
  count is one. First engine-8 observations are below; this is measured baseline
  coverage, not proof against other controller histories.

| Level | First saved star frame | Slot | Camera X |
| --- | ---: | ---: | ---: |
| 1-1 | 1229 | 0 | 2913 |
| 4-1 | 5362 | 2 | 3338 |
| 8-1 | 10285 | 0 | 5761 |
| 8-2 | 12415 | 3 | 3201 |
| 8-3 | 14461 | 0 | 3233 |

## Timer writers and relevant consumers

The evidence enumerates every named reference in the verified main source.
The table includes bulk-clear behavior separately. These are ordinary writer
paths; it is not a proof about hypothetical out-of-range indexes or altered code.

| State | Ordinary writers / consumers | Consequence |
| --- | --- | --- |
| `IntervalTimerControl` `$077f` | NMI decrements and reloads 20 at underflow (119–139); cold/warm startup memory clear; star-music restoration also reads zero (4123). Ordinary game/area initialization stops below `$077f`. | No controller handler writes a smaller phase. Area loading preserves it while resetting `FrameCounter`. |
| `TimerControl` `$0747` | `SetPRout` writes255 for injury/growth/flower/death (10599–10606); NMI decrements; `DonePlayerTask` and `ContinueGame` clear it (4592–4597, 2490–2501); area initialization clears it. | While nonzero, ordinary frame and interval countdowns stop; this cannot by itself add countdown updates. |
| `EnemyIntervalTimer,x` | Object-specific initialization/revival, common erasure, NMI interval decrement; the star writes6 and checks its own byte (9695–9712). | The duplicate-star mismatch between shared task and per-object timer is the distinct conditional shortcut. Ordinary ID dispatch does not run another enemy's timer setter on the star. |
| `ScreenTimer` `$07a0` | Reset to7 by `ResetScreenTimer`; game-over sets18 or clears0; initialization clears; NMI decrements at interval ticks (1210–1220, 972–980, 2470–2488). | Normal loading has no controller-based cancellation of its seven ticks. |
| `WorldEndTimer` `$07a1` | Victory message completion sets6; `PlayerEndWorld` waits (611–632). | Later than the calibrated final axe endpoint; no pre-final flag bypass supplied. |
| `ChangeAreaTimer` `$06de` | Side entry sets160/52; vertical entry sets48; engine2/3 and intro entry decrement directly (11303–11325, 11505–11513, 4304–4310, 4517–4529). | These direct countdowns are not interval timers. Initial side-entry zero skips the write but underflows to255 on its first decrement; E032 already retained that negative prerequisite. |
| `GameTimerCtrlTimer` `$0787` | `RunGameTimer` writes24 after a displayed-clock decrement; NMI decrements every ordinary update (5313–5353). | Freezing a zero timer can cause at most the ordinary next decrement before the routine resets it to24; it does not repeatedly drain the clock while frozen. |

The remaining `TimerControl` readers gate object movement/collisions and
animation, or choose the injury/growth/death/flower phase. None of the named
readers adds an interval update. Their exact labels and lines are in the JSON.

## Interruptions checked, with their limits

**Pause.** NMI reads controllers and runs the pause handler before timer updates;
paused state skips both those updates and gameplay (119–141, 186–190).
`PauseRoutine` is unavailable during loading tasks0–2 and imposes its own
43-count debounce (199–236). The sound engine's pause branch also skips music
processing and preserves music buffers; it does not clear the ending music
(`music-engine.asm:1–85`). RNG still updates, so this is not a full-state
equivalence claim. No skipped waiting stage follows from ordinary pause alone.

**Growth/flower versus injury.** Engines9/12 do not call the ordinary player
collision routine during their waiting animation (4548–4560, 4600–4625).
Injury engine10 resumes `PlayerCtrlRoutine` after the initial fifteen-update
hold, while the size-animation flag still suppresses movement. E043 already
closed the claim of free full-speed movement during this interval. BG collision
can run then and can replace engine10 with a flag or vertical-pipe transition.
That replacement does not itself clear `TimerControl`. A flag can lose the
normal timer-200 cleanup and retain the freeze longer; a new area clears it at
initialization. No reachable state here demonstrates a shorter waiting stage.

**Same-frame ordering.** Ordinary player BG collision precedes the normal enemy
loop. Normal enemy/power-up collision requires engine8 (10468–10496), so it
cannot ordinarily overwrite an engine2/3/4 transition that BG just installed.
Hammer collision is a separate exception without that engine8 check
(10375–10408), but still checks master timer, screen overlap and injury immunity.
An actual hammer/flag overlap plus a beneficial successor state would be needed;
the exception alone is not a timing result or an input-reachable setup.

**Vine and room loading.** Auto-climb and pipe routines set alternative entrance
state and enter ordinary initialization (4477–4529). `DisplayIntermediate` skips
the lives-screen stage for nonzero `AltEntranceControl`, an established route
property (950–980). The ready routine clears that value and override state
(4339–4349); an ordinary next-level flag ending does not inherit it for free.
The intro-pipe `DisableIntermediate` setter likewise belongs to its explicit
area-change path, and normal secondary setup clears the flag (2215, 4308).

E048 already closes ordinary music/clock>=186 slack as a free initialization
phase source. This audit does not reopen that arithmetic or claim all altered
music, loading or damage paths are impossible.

## Concrete reopening gate

Retain the shared-task/per-object-timer mismatch as a source-backed mechanism.
Before allocating a gameplay family, identify a controller-reachable path to
one of these exact prerequisites:

1. Two live ID49 objects without resetting `$0746`, including the second slot's
   actual interval timer and both objects' Y positions; or
2. A second real CastleObject creation after task4 begins, with a different
   zero-timer slot and no area-memory clear in between.

The present static data and ordinary parser sequence do not supply either one.
A genuine different parser/slot-creation mechanism would reopen the question;
a generic larger input grid would not test the missing prerequisite. There is
no new timing gain, record claim or global impossibility conclusion here.

## Appendix: late slot-5 fallback, return discipline and aliases

Additional source-only review, 2026-11-26. No new gameplay or manufactured state.
This explicitly allows the castle star to load after the player has reached
engine5; it does not assume the flag object must still be present then.

### A missing pole flag does not block engine4→5

There is an important correction to the initial suggested prerequisite:
`FlagpoleSlide` tests `Enemy_ID+5` against ID48, and its `NoFPObj` branch simply
increments `GameEngineSubroutine` from4 to5 and returns (4631–4647). Therefore
overwriting the pole flag before or during engine4 can cause an earlier switch
to the ending routine, rather than preventing the switch. This is a concrete
source branch worth retaining separately from duplicate-star countdown logic.

It does not yet establish a faster ending: Mario retains the contact pose and
state, the subsequent automatic movement/collision must work, music still needs
accounting, and an affordable source of five occupied ordinary slots must be
shown at the castle's third-column parse. If fallback occurs after engine5,
that switch has already happened and cannot be counted as a second saving.

After replacement, `FlagpoleRoutine` still sets `ObjectOffset=5`, but its ID48
test fails and it immediately returns before moving the flag or awarding its
score (5466–5473). It neither processes the star nor changes its interval timer.
The star instead runs once through the ordinary six-slot enemy loop.

### The normal return paths restore the loop index

The enemy loop writes `ObjectOffset` before each object, calls its handler and
the floating-score routine, then executes `INX; CPX #6` (4092–4098). For an ID49
star, every normal handler return preserves or restores the current slot:

- Tasks0/1 and task>=5 do not change X. The zero-clock exit of task2 likewise
  advances the task and returns without changing X (9587–9628).
- The nonzero-clock path calls `DigitsMathRoutine`, which temporarily consumes
  X as a digit index (2048–2080), then finishes through `EndAreaPoints` and
  `UpdateNumber`. `UpdateNumber` ends with `LDX ObjectOffset; RTS`
  (6037–6046), after all status-bar rendering. None of these routines writes
  the global `ObjectOffset`.
- Task3/4 drawing uses X as a sprite counter, but `DrawStarFlag` restores X
  from `ObjectOffset` before returning (9669–9693). Relative enemy-coordinate
  calculation also restores it (14126–14146).
- `FloateyNumbersRoutine` has unchanged-X zero/timer-expired exits. Its score
  path returns from `AddToScore` through the same `UpdateNumber` restoration;
  its drawing path again ends by restoring `ObjectOffset` (676–758).
- `JumpEngine` changes A/Y and temporary pointers, not X or `ObjectOffset`
  (1819–1833).

Thus a slot-5 star returns X=5; the loop increments to6 and exits. It is not
processed twice because status-bar or score rendering temporarily changed X.
`ObjectOffset` changes made later by blocks, cannons or `FlagpoleRoutine` occur
after this loop and do not restart it. Parser work is also after the loop, so a
new star created there first gets its enemy-loop call on the next update.

### Slot-5 timer and field writers

`EnemyIntervalTimer+5` is **$079b**. The RAM symbol table gives that address no
separate named timer alias. The real alias is **`EnemyFrameTimer+5 = $078f =
FrenzyEnemyTimer`** (`ram.asm:70–76`). Fireworks and other frenzy routines write
$078f, but the star's six-interval wait reads/writes $079b, not $078f.

Ordinary `$079b` writers are the NMI interval decrement, initialization clear,
the star's own task3 write6, and enemy-specific indexed routines that require
the corresponding object dispatch. `EraseEnemyObject` clears the timer along
with the object's flag and ID (8208–8218). Its zeroing is not a way to retain
an active ID49 with a newly cleared timer.

The other requested writer families have these limits:

| Writer family | Behavior while slot5 contains ID49 |
| --- | --- |
| `FlagpoleRoutine` | ID mismatch returns before any pole-coordinate/timer work. |
| `FlagpoleObject` | A newly parsed pole would replace slot5 with ID48 and increment its flag (3547–3567); it would not preserve the star. The ordinary source order consumes the pole before its ending castle. |
| `SetupPowerUp` | Directly replaces slot5 ID with46, then writes position/state/flag/attributes (6050–6082). It does not quietly modify a live star while preserving ID49. |
| Power-up handler | Reached by ID46 dispatch; it forces X and `ObjectOffset` to5 (6087–6089). Ordinary setup puts that ID only in slot5. A hypothetical misplaced ID46 would skip the outer loop ahead to its last slot, not replay the star through the normal ID49 path. |
| `Setup_Vine` / vine handler | Setup replaces the selected ID with47 (5573 onward); the handler's direct slot5 writes require that vine dispatch. Other vine slots return at the initial `CPX #5` test (5602–5604). |
| Enemy/frenzy allocation | `EnemiesAndLoopsCore` enters allocation only when the current slot flag is zero (6727–6739), so an active star slot is not an empty frenzy target. `RunStarFlagObj` clears the frenzy buffer on entry; it requests fireworks only from its task3 path. |
| Cannons | `ProcessCannons` visits only slots2,1,0 (5665 onward), not slot5. |
| Fireworks | Shared frenzy timer is $078f. Fireworks initialization locates the star to read its position/state, but writes the newly allocated fireworks slot, not the active star's interval timer (7639–7680). |

The 34 declared enemy streams have no ordinary direct spawn records for IDs46,
47,48 or49. This closes the raw-record route to a misplaced power-up handler
within the inventoried data; it does not prove anything about unshown parser
misindexing. All of the above assumes ordinary valid array offsets.

### Measured slot pressure before the baseline star loads

These are existing E025 after-frame rows immediately before each observed star
creation, not trials of delayed loading. Each is engine8. Slot5 contains ID48.

| Level / frame | Other active slots and IDs | Empty slots among0–4 |
| --- | --- | ---: |
| 1-1 /1228 | none | 5 |
| 4-1 /5361 | 0:18, 1:17 | 3 |
| 8-1 /10284 | none | 5 |
| 8-2 /12414 | 0:51, 1:0, 2:51 | 2 |
| 8-3 /14460 | none | 5 |

No retained row here demonstrates the fallback. A concrete next prerequisite
is now more precise: **five live ordinary slots when the castle star parses,
with the pole flag's replacement and `NoFPObj` transition actually observed**.
That could test a missing-flag slide shortcut even without two stars. The
source return/alias audit itself supplies no duplicated handler call and no
six-tick timer bypass from a single slot-5 star.
