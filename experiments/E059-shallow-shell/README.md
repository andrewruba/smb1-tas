# E059 — Shallow underfloor shell

## Hypothesis and objective

Parent record: R000. The input-only E015 deep-shell history stopped a Koopa at
Y206 and then kicked it through terrain at a constant height. That native
observation is a lead, not a usable route or an independently verified trick.
At Y206 the shell's collision box is below grounded Mario's feet.

The verified disassembly's `SubtEnemyYPos` adds62 with byte wrap; enemy Y194–255
skips background collision. Stopping a Koopa there sets state4 without adding
the falling bit. A later kick can set state132 and move it horizontally while
retaining its Y. This experiment attempts Y194–198, where a descending Mario
can still touch the shell from normal floor height.

The setup combines the early jump from E015's FCEUX-verified complete tie with
the braking approach from its deep-shell diagnostic. These inputs have not
previously been tested together. The fast route alone is not sufficient:
its relevant pre-contact enemy Y is193, which leaves background collision on.

Immediate success requires a living Mario and an ordinary Koopa in state4 at
Y194–198 for consecutive updates with unchanged actual Y. Milestones are only
candidate selectors; full RAM must establish the event, vertical stability and
contact order. Follow-up success requires a right kick, sustained terrain
traversal, living recontact, and a useful continuation. No local event counts
as a time saving. The scoring target is an 8-3 control-ready arrival earlier
than R000's13122, followed by original-start FCEUX verification of the entire
run at the calibrated displayed axe endpoint. Distance to an earlier ending
boundary for this new route is unknown.

## Reproduction and search bounds

`pilot.json` defines the finite initial family. Root parent is the pristine
R000 FM2; branch12037 means its first12037 rows have been consumed. The known
deep history is reconstructed with explicit P1 edits rather than relying on
its historical dirty-source run. All headers, P2, commands and unaffected
inputs remain byte-exact. Simultaneous opposite directions remain permitted.

The native V3 bounded harness uses controller inputs and complete-machine
checkpoint restores, with read-only RAM snapshots. No RAM, ROM, register or
physics writes are permitted. Full RAM is retained through the contact window;
event context and independent baseline restoration checks remain enabled.
The initial horizon is12160. Any expanded family or downstream continuation
must receive a separate committed definition before gameplay.

`definition.json` pins the config, inputs, relevant source, and toolchain.
The clean commit introducing it is the pilot's search-definition commit.
Commands from the repository root:

```sh
python3 scripts/try_inputs_v3.py --config experiments/E059-shallow-shell/pilot.json --check
python3 scripts/try_inputs_v3.py --config experiments/E059-shallow-shell/pilot.json --out local/experiments/E059/pilot-001
```

Use fresh output paths. Full trial movies, RAM traces and logs stay in ignored
`local/experiments/E059/`; selected movies and compact evidence belong here.
Selected novel mechanics require an original-start pinned FCEUX replay before
being treated as verified. Native playback alone cannot promote a record.

## Results and conclusion

The initial15 native histories completed14,005 emulator updates with123
independent baseline restoration comparisons. None produced a shallow stop or
kick. Five original-jump histories reproduced the suspended Y206 shell; these
later fall with Mario, so engine8 alone would incorrectly imply survival.

The early jump advanced Mario by4.375px and changed the third demotion from
12091/Y169 to12089/Y162. The `early1-left8` history stopped the shell at Y193
on12107, but it resumed falling as state2 on12108. This confirms why a one-frame
state4 test would select a false positive. Compact raw evidence is retained in
`pilot-evidence.json`; the full native output is local-only at
`local/experiments/E059/pilot-001/`. No section or finish was measured.

### Phase correction, defined before playback

`phase.json` and `definition-phase.json` append seven policies plus the automatic
R000 baseline. Five replace the early jump's A-only mask with Left+A, retaining
the original horizontal input while advancing the jump. Two keep A-only but
extend the early Left hold from8 to9/10 updates before the later eight-update
brake. Branch, horizon, observations and acceptance gates remain unchanged.
Budget:13,144 emulator updates. Run the V3 commands above with `phase.json` and
a fresh `local/experiments/E059/phase-001` output. This is untested preparation,
not a prediction that the enemy trajectory remains unchanged.

See `results.csv` for separately measured results. No promoted record.

### Shallow shell found; recovery family defined

The eight phase-correction histories completed13,144 native updates with123
restoration comparisons. `early-left10-tail8` produces the intended state:
third demotion12091 at enemyY169/MarioY167, shell stop12107 at Y194,
unchanged shell Y through12122, and a left kick12123. Its selected full movie
is `candidates/shallow-left194.fm2`. Mario then falls into the one-tile pit.
This is a useful mechanism/setup candidate, not a surviving route or timing
improvement. `phase-evidence.json` retains raw checkpoints. FCEUX verification
is pending, and the inherited suffix is not a successful continuation.

`definition-recovery.json` and `recovery.json` define24 policies from the
completed12107 stop. Left holds of10/12/14 updates move Mario to the shell's
left, then Right+B prepares recovery; first fresh jump12125/12128/12131/12134
is held8/16 updates. The fixed12220 horizon measures kick direction, floor
recovery, cannon clearance and a separate moving-shell restop. It does not
assume the shell remains catchable: shell speed3 exceeds Mario's2.5px/update.
The input-only budget is15,045 updates including automatic parent and replay
control. Use the V3 command with `recovery.json`, `--movie
experiments/E059-shallow-shell/candidates/shallow-left194.fm2` and a fresh
`local/experiments/E059/recovery-001` output.

All24 recovery policies kick right on12123 and return to the floor on12124.
Fifteen later land on the cannon, but none recontacts the moving shell; all
inherited single-jump continuations eventually fall. The earliest retained
cannon landing is12147 at X2788.0625/Y144 (`left10-jump12125-h8`), a useful
living checkpoint despite the later failed suffix. The shell then outruns
Mario and is retired at12219 in that history. These are native observations.

### Original-start verification definition

`definition-verification.json` pins the selected recovery movie
`candidates/shallow-right194-cannon.fm2`, original-start FCEUX2.8.0/NTSC/original
PPU, ROM, native evidence and read-only observer. `verify.py`/`verify.lua` adapt
E056's completed-frame ownership checks because the native bounded harness
does not establish FCEUX equivalence. Limit12160,156 full-RAM samples,53
overlapping native samples,180-second wall-clock limit. The observer changes
no controller inputs or game state. All input commands/P1/P2 are independently
reconstructed from the native parent's movie and explicit edits.

```sh
python3 experiments/E059-shallow-shell/verify.py --check
python3 experiments/E059-shallow-shell/verify.py --movie experiments/E059-shallow-shell/candidates/shallow-right194-cannon.fm2 --out local/experiments/E059/fceux-right-001
```

This verifies the mechanism and cannon recovery only. The selected movie's
later suffix is known to fail; no full-run timing or record claim follows.

FCEUX verification completed from a clean9b13bbd:12,160 completed frames,
156 RAM snapshots,53 recovery comparisons plus70 creation-prefix comparisons.
All123 full-RAM pairs match the native histories, including8,856 explicitly
decoded values. The shell stays at Y194 for16 samples before moving right
3px/update; Mario lands on floor12124 and cannon12147. `evidence.json` retains
compact checkpoints and provenance; `check_evidence.py` rechecks the frozen
archives without starting an emulator. The three native batches total48
histories,46 distinct movies,42,194 updates and359 restoration comparisons.

The [conditional payoff audit](payoff/README.md) bounds a single ordinary fast
kick/hop at this cannon. The cannon's side collision forces a speed loss before
the useful recontact. It does not rule out other positions or mechanisms.
Collision evidence must use the stored bounding boxes: enemy movement occurs
after player contact, so the recorded post-frame enemyX can be3px ahead of the
position used for that contact. Full RAM and both coordinates prevent that
otherwise misleading inference.

### Transport toward ending inventory, defined before playback

`transport.json` and `definition-transport.json` test a different payoff: retain
the moving shell as a high-slot enemy toward E051's five-slot castle-star
condition. This requires a living second jump from the cannon, suitable final
paratroopa allocation, and three cannon Bills in low slots. Shell retention
alone is insufficient, and no such formation has been demonstrated.

From the verified12147 cannon landing,18 policies jump at12148/12151/12154/
12157/12160/12163 for8/16/24 updates, with Right+B otherwise through12320.
Budget15,607 updates,19 logical episodes including parent. Full RAM observes
the next floor, actor loading/retirement and final paratroopa slot. This ends
before a scored ending; any continuation requires a new committed definition.
Use V3 with `transport.json`, the `shallow-right194-cannon.fm2` parent and a fresh
`local/experiments/E059/transport-001` directory.

The19 histories completed15,607 updates with173 restoration comparisons.
Seven reached the next floor. No history reached a late five-slot formation,
final paratroopa in3, or the shell/para pair. Three histories survive through
12320, at X2930–2946, after losing the shell. Other apparent engine8 states
below the playfield are not surviving setups. These observations are in
`transport-evidence.json`; `check_transport.py` independently rechecks them.
Combined native scope is67 histories and57,801 updates; the original-start
FCEUX verification remains the12160-frame mechanism/recovery check above.

The retained shell could in principle supply the fifth actor: Bills in0–2,
final paratroopa in3 and shell in4. Ordinary enemies must be allocated or skipped
appropriately; keeping the shell does not automatically establish that lineup.
The failed parent loads the Buzzy into3 after falling, so that observation
must not be mistaken for a surviving allocation constraint.
The three surviving repaired histories actually skip that Buzzy: old Koopa3
retires12215, enemy data offset advances41→43 on12216, and slot3 remains empty
with no active Buzzy. The shell then erases12246–12251 before the camera reaches
the final paratroopa's2945–2993 loading window. This establishes one useful
loading prerequisite, not the final lineup;15 pinned observations preserve it.

The current stop also misses the scoped E051 pre-overwrite wrap budget. From
12107/X2786.125 with ordinary camera separation, even granting instantaneous
running cap and favorable terrain, the reviewed offset bound gives contact
at least `12107 + ceil((3446 - 2786.125 + 189)/2.5) = 12447`.
At clock339, the optimistic task4 bound is `12447 + 24 + 339 + 33 = 12843`,
15 updates past the12828 gate. This bounds this setup plus ordinary subsequent
camera/position behavior, not a new position writer or all uses of the shell.
Further refinement of this late setup is not justified as a faster-run route.
Retain the verified mechanic for earlier, cheaper setups or other levels.
