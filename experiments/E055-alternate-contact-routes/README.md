# E055 — Alternate contact routes

Parent record: R000. The objective remains an earlier correct pre-final section
or a calibrated displayed8-4 finish before17868. This finite source and retained
evidence pass looks for a different route or interaction, not a wider ordinary
movement grid. No new controller history or emulator run is defined here.

## Questions and scope

1. Does powered Mario gain a useful pipe/ceiling route that pays for acquisition?
2. Can a different ordinary pipe contact select an earlier emergence pose?
3. Can an upstream shell or later paratroopa bounce replace the8-4 walljump?
4. Can the final8-2 paratroopa become a useful moving shell beyond the cannon?
5. Can revealing the hidden block atX2400/Y144 create a useful8-4 support?

Source is the byte-identical PRG0 disassembly, paired with unchanged retained
movies, terrain and RAM observations. Each arm records exact pins, observed
states, source assumptions and excluded interactions. Conditional source states
are not controller-reached fixtures, and useful local geometry is not a section
or finish saving. Inherited object physics must be considered separately from
ordinary floor-launched hop bounds.

The initial source review precedes this catalog entry. Completed notes will be
pinned in `definition.json` before the combined offline reproducibility check;
this does not retroactively describe the review as a predefined gameplay search.
No new masks, seeds, savestates, replay horizon or emulator version changes are
part of the offline check. A useful input pilot requires a separate exact,
committed definition and controller-only execution.

## Separate checks

- [Powered pipe routes](powered-pipe-route/README.md): compare actual geometry,
  breakable terrain and previously measured full-speed routes.
- [Entrance pose](entrance-pose-route/README.md): separate prospective
  destination, initialization latch and emergence-mode writers.
- [Shell-assisted raised pipe](shell-pipe-route/README.md): inspect transport,
  existing two-stomp coverage and the later-pair bounce deadline.
- [Final paratroopa shell](shell-flag-route/README.md): inspect conversion,
  the final stair and independently observed initial arcs. Its separate
  [inherited-velocity check](shell-flag-route/inherited-vertical-prerequisite.md)
  accounts for the reviewed previous occupants rather than assuming the ordinary
  hop is a universal initialization bound.
- [Revealed hidden block](revealed-block-route/README.md): distinguish actual
  recorded activation coverage from the conditional reveal/rejump timing bound.

All five source/evidence arms are frozen. Their combined reproducibility check
will run after the definition commit:

```sh
python3 experiments/E055-alternate-contact-routes/check.py
```

The checker verifies pins, reconstructs three generated fact files in temporary
directories, checks the revealed-block evidence in memory, and independently
rederives selected entrance rows and source destination records. It loads no ROM
and does not run an emulator. Full historical traces remain ignored local-only
prerequisites. Compact facts, scripts and bounded findings are committed here.
R000 remains the only record; no saving or global route-optimality claim is made.
