# Existing room-predicate check

Separately requested offline check, 2026-11-26. No old configuration or evidence
was changed; no emulator was launched. `check_room_predicates.py` hashes23 inputs
and rescans192,858 retained trace rows representing123 recorded histories, plus
128 previously selected continuation results. These counts include controls and
equivalent movies; they are not counts of new or unique controller histories.

## Finding: no demonstrated false negative or timing correction

| Check | Original predicate beyond world7/level3/mode1/task3/engine8 | Offline result |
| --- | --- | --- |
| E001 water calibration | type0, pointer2/entrance0 | All five original-start control traces retain first hit16719 after dropping the destination pair. |
| E034 second castle room | type3, pointer229/entrance7, player page7 | All100 traces retain the same first hit: baseline plus two controls15917;97 changed histories have no hit by15980 even without the pair. |
| E032 final castle room summary | type3, pointer229/entrance1, player page16 | All18 traces retain the same first hit: baseline/no-op17589;16 changed histories have no hit by17950 even without the pair. The experiment's actual endpoint target is the axe mode transition, not this auxiliary room field. |
| E038 raised-pipe continuations | type3, pointer101/entrance12, player page12 | All64 selected continuations already report control at entry+170:63 at16354 and one at16355. |
| E039 water continuations | type0, pointer2/entrance0 | All64 selected continuations already report control at entry+170; earliest16719. |

The full-trace comparisons remove only the two prospective destination checks;
they preserve the original area type, position page where present and control
state. They do not substitute a generic engine8 hit in the wrong room. No
previously rejected arrival appears under that relaxation.

E038/E039 retain entry and terminal full RAM and scored ready frames, not a
per-frame continuation trajectory. Their terminal AreaData/EnemyData pairs equal
the corresponding R000 control (castle41980/40479 and water44738/41371), and
every selected entry-to-ready interval is the ordinary170.
This supports no known scoring delay, but it cannot independently reconstruct
every first control update. Unselected entries were not replayed or rescored;
their initial prospective-pair ranking is a different selection question.

## Why live destination bytes are still unsuitable as general room identity

`ParseRow0e` writes AreaPointer($0750)/EntrancePage($0751) while the current
scene is running (`prg.asm`6997–7013). It selects the next entrance; it does not
change the currently loaded AreaData($e7/$e8) or EnemyData($e9/$ea).
`GetAreaDataAddrs` masks AreaPointer to its type and low five bits
(3952–3996), so pointer101/$65 and229/$e5 both select CastleArea6.

The retained R000 initialization hooks and control milestones illustrate this:

| Visit | InitializeArea frame and incoming pair | First normal control | Live pair at control |
| --- | --- | ---: | --- |
| second castle section |15796:229/7 |15917 |229/7 |
| third castle section |16233:101/12 |16354 |101/12 |
| water |16598:2/0 |16719 |2/0 |
| final castle section |17468:101/16 |17589 |229/1 |

The final room is the decisive counterexample to treating the live pair as a
room label: the room loaded from101/16, then its parser selected229/1 before
normal control. E032 already uses the observed229/1 pair, so this example does
**not** expose an E032 mistake.

The original water predicate also stops matching while still in that water
room: R000's first changed live pair is101/16 at17275, before side entry17415.
Likewise E034's pair changes from229/7 to101/1 at15967 while Mario remains in
the intended section. These later changes do not alter either first-hit score.
They matter if the same predicate is reused as a persistent room-membership
test or for a future altered initialization.

## Proposed observer contract for future experiments

Keep three distinct facts:

1. **Selected destination:** current AreaPointer/EntrancePage, useful for pipe
   selection and its camera prerequisite.
2. **Loaded scene identity:** capture pointer/page/AltEntranceControl at the
   verified InitializeArea hook (currently $8fe4), then retain the resulting
   loaded AreaData and EnemyData addresses and initial screen-left page after
   GetAreaDataAddrs. Preserve an initialization serial because several8-4
   sections share the same underlying castle data. Do not infer identity from
   the mutable pair on a later frame. A low-bit-normalized pointer alone also
   cannot distinguish castle sections with different entrance pages.
3. **Ready/finish event:** first world/level/mode/task/engine control state after
   that initialization, with appropriate arrival geometry and scene identity.
   Keep later room membership independent of the prospective destination.

A useful diagnostic assertion is to log both the historical strict first hit
and this initialization-aware first hit, plus any mismatch with a short RAM
window. Such a mismatch is a review signal, not automatic promotion. For any
candidate improvement, original-start pinned FCEUX replay and the calibrated
displayed axe endpoint remain authoritative. This audit recommends observation
changes only; it does not modify shared tooling or claim a recovered gain.
