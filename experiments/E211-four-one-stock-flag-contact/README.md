# E211 · Change the last stock 4-1 flag-base contacts

R000 grabs the pole at Y164 on 5424, starts castle task 2 on
5550 and sets the six-interval timer on 5923. On this ending
path, a timer write by 5914 can move playable 4-2 from 6584 to
6563. Score the actual playable split and the original-start
displayed axe and completed ending against 17,868 frames.

## Starting observations

The stock movie reaches X3587.9375/Y162 with raw speed 40 on
5417. It lands inside the flag base on 5421 and grabs on 5424
while moving left. E199's separately verified brick route
instead reaches X3586.9375/Y176 on 5417 with raw speed zero
and cached running speed 40. Its earlier comparison chose A on
5418 and varied the directions on the first two jump updates.
It did not try arbitrary controller choices on the remaining
floor or compare the stock late descent.

The same pole and floor metatiles occur 432 pixels farther
east than the 1-1 geometry in E127. The left shaft band starts
at X3590. An ordinary running jump from the left can stay
just west of the lower side contact on the first rising
update and reaches at most X3589.4375 on its second, when
Y166 is available. The stock movie's actual later floor is
already inside the base. An earlier or differently directed
correction could change the jump from that interior floor.
`DoFootCheck`, `ImpedePlayerMove`, `HandleClimbing` and
`ClimbingSub` govern the resulting grab and castle departure.

## Finite comparison

Use the original R000 input and E199's tracked cached-floor
movie through 5417. Pin both movies, the archived R000 RAM,
the pinned E199 FCEUX trace and measured E025 terrain. Check
the translated E127 vertical/contact and E167 horizontal
recurrences on every saved stock update through the 5424
grab and every saved E199 update through 5427. Check the
ordinary stock castle walk against the observed task-2 frame.

From each pose allow each distinct effective directional and
A/B choice through 5428. Keep exact movement-state matches
once per layer. Stop expanding any pole grab. Apply E167's
permissive necessary horizontal and vertical checks for a
direct grab. State or transition cap exhaustion leaves its
arm incomplete. Limits are 350,000 retained poses per layer
and four million evaluated transitions per arm. E127's local
model omits enemy interactions. The pinned game traces show
no ordinary enemy in the window.

Compare new direct contacts and the projected ordinary Y164
castle timer. Choose at most four distinct promising contacts
per root. Replay one actual comparison and its restoration
against each parent through 6605, plus the selected inputs.
Record actual flag contact, castle task 2, timer write,
playable 4-2 and controller state. FCEUX from power-on must
confirm any useful changed contact. A qualifying split earns
a full calibrated replay. Keep exhaustive output ignored.

```sh
python3 experiments/E211-four-one-stock-flag-contact/compare.py check
python3 experiments/E211-four-one-stock-flag-contact/compare.py model
python3 experiments/E211-four-one-stock-flag-contact/compare.py replay
```

## Verified result

Both model arms complete. The stock approach evaluates 721,394
transitions and yields ten distinct direct-contact classes, all
at Y164. The cached brick floor evaluates 467,776 transitions
and yields no direct contact through 5428. No contact reaches
the modeled 5914 timer deadline. The controls match 17 saved
movement updates and the stock timer write on 5923.

Four changed stock histories replay in the native harness. The
[furthest direct grab](candidates/farther-direct-grab.fm2)
reaches X3593.3125 on 5424, **1/8 pixel farther east** than R000
at the same height and moving direction. Castle task 2 remains
5550 and the timer remains 5923. All four histories start
playable 4-2 on 6584. The unchanged cached brick comparison
does not reach the flag or the next section by 6605.

Pinned FCEUX replays the selected changed movie from power-on
and matches all 256 overlapping native values. The internal
axe occurs on 17,867, the displayed axe on **17,868**, and the
ending on 18,757. The three finish images match the baseline
calibration byte for byte. The comparison applies to the two
observed starting poses and the stated local input window.
[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 19000 \
  --movie experiments/E211-four-one-stock-flag-contact/candidates/farther-direct-grab.fm2 \
  --out local/experiments/E211/fceux-farther-grab-new
python3 experiments/E211-four-one-stock-flag-contact/catalog.py \
  | diff -u experiments/E211-four-one-stock-flag-contact/evidence.json -
```
