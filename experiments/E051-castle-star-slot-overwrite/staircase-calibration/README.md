# One input-transplant calibration before slot-pressure trials

This is a diagnostic, not a speed candidate. The attributed Mars608/HappyLee
walkathon movie reaches a high staircase support while Lakitu remains active:
its verified frame 7469 has X3416.5, Y64, camera3177, grounded state and raw speed
24. Waiting above floor enemies may be more controllable than standing among
falling Spinies. Whether four Spinies can survive the later camera advance is
still unproved.

Use R000's original movie, headers, reset history and both controllers through
frame 3981. Replace only P1 masks at 3982–6400 with donor rows 5137–7555, in
order. Preserve simultaneous directions, P2, commands and all other rows.
`config.json` encodes that one exact history with 166 mask runs. It does not
adapt to emulator state. No waiting or recovery inputs are authorized by this
definition; they require a separate measured setup and finite configuration.

The existing native bounded V2 runner handles the resulting ordinary R000
movie. It neither replays the donor's incompatible native startup nor imports
donor state. This transplant is a new controller history and must establish
its own actual state. The two saved 4-1 entries agree on movement, room and
interval, but differ in internal frame counter and RNG. Donor frame 7469 maps
to 6314 only as an input-row correspondence.

Branch after 3981 consumed rows; end at 6400. Evaluate one changed history,
one automatic baseline and one exact baseline restoration control: at most
11,238 emulated updates. Full RAM is retained at 3981–3990 and 6000–6400.
Diagnostic milestones watch high grounded stairs with camera below 3200 and
live nonretreating Lakitu, five ordinary occupied slots, and a castle star in
slot 5. These are not comparable-section scores. No earlier finish is expected
from a walkathon-derived diagnostic.

Before a waiting family, require actual small-Mario high support, camera below
the Stop_Frenzy threshold, active Lakitu and measured enemy/clock/position state.
If this exact transplant fails, preserve the failure and review its first cause;
do not silently repair the donor or broaden this configuration.

```sh
python3 experiments/E051-castle-star-slot-overwrite/staircase-calibration/check_definition.py
python3 scripts/try_inputs_v2.py --config experiments/E051-castle-star-slot-overwrite/staircase-calibration/config.json --check
python3 scripts/try_inputs_v2.py --config experiments/E051-castle-star-slot-overwrite/staircase-calibration/config.json --out local/experiments/E051/staircase-calibration-001 --timeout 180
```

The checked definition pins original movies, toolchain, source, configuration
and the existing FCEUX donor trace. Full output stays local; retain compact
observations and a selected complete FM2 only if they establish a useful setup.
Any timing candidate still needs an earlier correct section and an independent
original-start pinned FCEUX finish using the calibrated displayed endpoint.
