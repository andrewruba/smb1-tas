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

## Compose the new fraction with measured departures

All 60 changed scouts meet the stock X and warp
activation on 7596 and reach X942.0625/Y32/raw 40 on
7620. The distinct fractions from the changed routes
are 0, 48, 112, 136, 144, 192, 200, 216, 240 and 248.
The selected one-update jump on 7542 lands at
X787.0625/Y32 on 7558 with fraction zero.

Keep that exact movie through 7558. Until 7620 use
Right+B or B alone on each update, retaining only
motion that stays at raw 40. Keep one path per exact
horizontal state. Match those states to the E132
records on 7620 and carry their original masks to the
first roof run-off. E132 keeps the same X on 7620,
the same vertical force down and the same active warp.
The only modeled change during the subsequent turn is
the retained vertical position fraction.

From each matched run-off, reuse E145's source
movement and all four horizontal masks before Y56.
Use Left below Y56 and stop on landing or 7662. Score
the actual contact envelope and the X812.9375 mouth
deadline under the two-unit acceleration allowance.
Both new low fractions, 0 and 48, have the same
collision bands in this fall and the same Y128 landing
update. The calculation checks these bands against the
loaded right-side roof and pipe. Use zero as the
actual representative, with at most 12 million movement
advances and one million retained states per update.
Replay up to 20 distinct leaders from their exact
controller histories, including a clean and a contact
branch if both exist. Native playback must prove the
composed 7620 state and modeled support. A qualifying
return still needs a separately measured Down entry,
8-1 control and full-run verification.

```sh
python3 experiments/E162-four-two-roof-landing-phase/turn.py screen
python3 experiments/E162-four-two-roof-landing-phase/turn.py replay
```

## Expand the matched acceleration phases

The first preparation reaches 27 of the prior horizontal
setup states and matches 324 observed departures. It gives
X936.25/Y128 at raw −24 on 7660. The relaxed return reaches
X814.75 on 7710, 1.8125 pixels short. Broaden the horizontal
phase coverage while holding the verified fraction zero
and the same stair jump and vertical coordinates.

The fresh A on 7542 is already released on 7543. From
7543 through 7557 Mario is airborne at raw 40. Allow 0–15
consecutive B-only inputs beginning on 7543. These inputs
omit the usual capped addition of 228 to horizontal force
without changing position. No A or direction is changed
on the launch, and Right+B returns no later than the landing
on 7558. For each starting force, reuse the ground
preparation, matched E132 releases and the same movement
screen. Keep the 12-million-advance and one-million-state
limits and the same 20-replay selection. This separately
defined comparison checks whether additional reachable
horizontal phases can use the extra invalid-foot update.

```sh
python3 experiments/E162-four-two-roof-landing-phase/turn.py screen --wide
python3 experiments/E162-four-two-roof-landing-phase/turn.py replay --wide
```

## Verified results

The widened screen reaches all 76 measured horizontal setup states and
912 recorded run-offs. It completes 10,013,284 modeled updates with no
qualifying World 8 pipe position. All 20 selected native replays in each
screen match the modeled support frame, X, speed, and acceleration phase.

Pinned FCEUX from power-on confirms the [zero-fraction roof setup](candidates/zero-fraction-roof.fm2),
including the unchanged warp activation on 7596. The [clear drop](candidates/clear-drop.fm2)
lands on 7660 at X936.25/Y128 with raw speed −24. Even the relaxed return
reaches only X814.75 on 7710, **1.8125 pixels short**. The [corner contact](candidates/corner-contact.fm2)
hits the roof side on 7640 at Y47 and loses its horizontal speed. It lands
on 7661 at X939.125/Y128 with raw speed −24 and projects 7.1875 pixels
short. The three FCEUX traces agree with all 124 overlapping native RAM
samples.

The tested low fraction preserves pace and warp activation but does not
improve on E145's 13/16-pixel projected miss. The selected movies verify
the setup and landing. No earlier pipe entry, playable 8-1 split, or
displayed axe was measured. Other vertical phases and different roof
departures remain outside the corner screen.

[`catalog.py`](catalog.py) reproduces the [compact evidence](evidence.json)
from the local-only input batches, model reports, and pinned replay traces.
