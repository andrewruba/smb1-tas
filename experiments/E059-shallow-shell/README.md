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

Defined; no new gameplay results yet. Existing deep-shell evidence and source
reasoning motivate a small pilot, not a claim that shallow transport works.
See `results.csv` for separately measured local, section and full-run results.
No promoted record.
