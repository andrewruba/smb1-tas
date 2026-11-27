# Route-state writers and 8-4 loops

Source/retained-evidence audit, 2026-11-26. Zero emulator launches, new controller
histories, game-memory writes or external retrievals. `audit.py` pins ten inputs,
decodes the ordinary source records, and saves sixteen selected R000 rows in
`facts.json`. E033, E048, E051 and E053 coverage was read first. This does not
reopen ordinary destination loading, injury, missing-pole endings or late4-2.

## Surviving state does not supply a new completion writer

`InitializeArea` clears memory through $074b and separately clears
$0780–$07a1 (`prg.asm`2135–2143,2254–2273). This erases enemies, the frame
counter, LoopCommand($0745), StarFlagTaskControl($0746), TimerControl($0747),
WarpZoneControl($06d6) and both multi-loop counters($06d9/$06da).
AreaPointer($0750), EntrancePage($0751), AltEntranceControl($0752), player
size/status, JoypadOverride($0758), world/level/area numbers and interval phase
survive that clear. Preserving a value is not a way to select it by input.

- `ParseRow0e` sets the prospective pointer/page from the current enemy stream
  (6997–7013). E033 already covers its ordinary camera prerequisite.
- The castle loopback only subtracts four pages from Mario, camera, renderer
  and parser state; it neither advances AreaNumber nor selects a new room
  (6762–6789). It preserves the prospective destination. The world7 multi-loop
  counters do not grant passes in world8 (6792–6839).
- The other direct level advance is `NextArea`: ordinary StarTask5 completion
  calls it, and the header-selected intro-side-pipe arrival calls it
  (4300–4310,4654–4699). CastleArea6 header `$5b,$06` selects entrance control3,
  not the intro controls6/7. No earlier caller is supplied by the current rooms.
- Cloud falling uses CloudTypeOverride, which is cleared and reloaded only
  from a cloud-style area header; it sets alternate entrance3, not AreaNumber
  (4033–4047,4430–4472). CastleArea6 and WaterArea3 are not cloud headers.
- The ordinary ready routine clears AltEntranceControl and JoypadOverride
  before normal control (4339–4349). The preserved alternate-entrance byte
  cannot be assumed to bypass a later flag's lives screen. E053 already covers
  the actual hammer/firebar interruption exception.
- ContinueGame reloads the normal world/area pointer; all world8 halfway
  entries are zero (2391–2398,2416–2448,2489–2502). A death does not retain a
  later-room restart here.
- Final victory mode is selected by the axe foot-collision path
  (11208–11214,11344–11351). Killing Bowser or changing a prospective pointer
  is not the calibrated displayed finish.

## Distinct conditional mechanism: suppress the loop dispatcher

`EnemiesAndLoopsCore` checks an active slot first. Only an empty slot enters
`ProcLoopCommand`, apart from the parser-task7 gate (6726–6748). Therefore six
active enemy flags throughout a loop's page/column-zero opportunity would
prevent its loop check. **Five ordinary slots do not suffice:** empty slot5
checks the loop before ProcessEnemyData applies its special-slot spawn guard
(6861–6877). This conditional mechanism differs from E051's five-slot castle
allocation, but no six-slot castle setup is established.

The first loop's R000 evidence is explicit: after15740 the renderer is
page6/column0/parser-task0 with slot5 empty; on15741 the loop runs and subtracts
1024 from Mario and camera. Parser scheduling alone does not remove this
opportunity: IncrementColumnPos runs once at the end of the update; the new
column is checked by enemies before the following parser update
(4080–4159,2538–2582). Reaching column0 leaves at least the next gameplay check.

The source has three world8 loop tests, at renderer pages6,11,16, each requiring
player Y=$f0 and state0 (6753–6759,6792–6817). Ordinary BG contact cannot set
ground state atY240: it changes standing/climbing to falling and rejects Y>=207
before foot landing (11100–11129,11217–11233). Platform contact first rejects
Y>=208 (10916–10919,10940–10942,11064–11076). These gates alone are **not** a
global proof: a later platform position writer can change Y after contact, and
the loop compares only low Y, not Y-high. Here the only pre-loop platform in
CastleArea6 is horizontal ID40 at fixed Y208; it places Mario atY176
(7935–7938,10083–10107,11042–11060). Retained R000 records130 such platform rows,
all Y208/high1. Later loop sections supply no platforms. A genuinely different
late position writer would be needed to establish a correct-loop pass.

## Missing six-slot creation prerequisite

The sequential castle source has one small block: hidden coin atX2400/Y144.
There is no mushroom, vine, star or 1-up block to supply special slot5. The
pre-loop enemy stream has no Bowser or long-firebar duplicate; those creation
paths therefore do not fill that slot before these loops. Piranha rendering
and enemy groups honor the five-slot limit (3433–3435,3472–3484,7808–7815).

Flying-Cheep frenzy occurs at sourceX3536, followed by stop-frenzy at3744.
Ordinary successful fish initialization uses only slots0–3 in hard mode
(7414–7433). There is a precise exception that must not be hidden: the initial
EnemyFrenzyQueue path sets its selected slot's active flag **before** calling
the initializer (6843–6853). If all five ordinary slots were occupied by
non-fish when that first queue was consumed, it could activate slot5 even
though the fish initializer returns at its slot cap. No such inventory is
supplied here: the third room starts with three plants, and the next plant at
3656 is parsed after the3536 frenzy trigger. AreaFrenzy also suppresses its
queue whenever ID20 already appears in slots0–4, regardless of active flag
(3158–3174). This is a missing reachable setup, not a statement that every
unusual parser history is impossible.

R000 normal engine8 samples in castle visits14/15/16 have at most five active
objects and no active slot5. These are observations, not exhaustive searches.

## Payoff gate and next useful observation

Skipping the first backward coordinate remap alone is not a time saving.
The meaningful conditional target would be crossing the third renderer-page16
loop in normal control and actually traversing into the final corridor without
the water visit, then reaching the calibrated displayed axe endpoint earlier.
Continuous terrain/scroll feasibility and a survivable slot inventory are not
established. No new input pilot is justified from this audit alone.

If another mechanic supplies slot5 or a late Y/state writer, log the exact
loop check (CurrentPageLoc, CurrentColumnPos, LoopCommand, parser task, all six
flags/IDs, player Y/high/state, and loaded scene identity). Require the intended
later corridor and normal control; score the full displayed finish. The separate
`room-predicate-audit.md` checks whether the existing arrival predicates already
missed anything solely because prospective destination bytes changed.
