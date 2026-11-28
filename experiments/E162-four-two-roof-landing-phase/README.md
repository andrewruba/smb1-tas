# E162 · Change the fractional landing phase on the 4-2 warp roof

E122 takes the World 8 pipe on 7711 and starts playable
8-1 on 7933. The earlier conditional gate is pipe entry
by 7710 for 8-1 on 7912. A real earlier arrival needs
full original-start timing in pinned FCEUX 2.8.0 through
the displayed axe and ending. R000 remains at 17,868.

E145 tested the same vertical phase across its 912 first
roof departures. They inherit position fraction 248 from
the last roof-landing jump. `LandPlyr` clears vertical
speed and its force but leaves the vertical position
fraction. Keeping a different remainder may change the
first descending foot or side obstacle without changing
the visible Y32 on the roof or the horizontal pace.
With falling force 144, values below 64 should yield
Y47 rather than Y48 on the eighth falling update,
keeping the invalid-foot band open one more update.
The floor snap will also be later unless some other
contact changes the fall. A new vertical phase is
a setup and is judged by the actual return.

## Fixed initial scout

Use the exact original-start E123 `earlier-high-floor.fm2`
through 7540. It is grounded at X742.0625/Y48 on the
highest step, moving right at raw 40. Use Right+B on
all later movement updates through 7620 and add a
fresh A on 7541–7545, held for 1–12 updates. Preserve
controller 2 and all original movie commands.

Run the 60 changed histories and the automatic direct
and restored comparisons through 7620, at most 12,500
native advances. Record full-speed Y32 support, actual
warp activation, and stored vertical fraction at the
braking setup. Keep output under ignored
`local/experiments/E162/`. A distinct phase with the
same horizontal pace and warp selection earns a
separately defined roof-edge comparison.

```sh
python3 experiments/E162-four-two-roof-landing-phase/scout.py --check
python3 experiments/E162-four-two-roof-landing-phase/scout.py
```
