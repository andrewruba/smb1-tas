# E375 · Bound shelf carry from late 4-2 upper-gap contacts

E370 completes first contact on 6788 and 6789 but reaches its limits
in some later departure partitions. Its fastest first-contact class
starts the carry at raw speed zero and X468.9375 or farther west.
Test whether an unseen contact on 6790–6794 can still combine early
running pace and enough camera hold. Work backward from the carry
requirements so the result covers unknown controller phases without
rerunning the broad approach.

R000 is the parent. The carry gate is X564.125 at raw speed 40
with at least 132 integer camera pixels on 6843. Any real change
must enter the intended 47/0 source pipe by 7160, keep that destination
through descent, take the World 8 pipe by 7710, and reach playable
8-1 by 7912. Use an original-start calibrated displayed axe check.

## Bounded comparison

1. Verify the E128 and E344 pinned starts and E370's checked X and
   camera constraints. Start from the full generous envelope for a
   first westward deep-foot or side correction on 6790–6794. The
   raw speed is zero, the hold timer is 16, and the separation is
   at most 111 integer camera pixels. Grant the farthest X, most
   favorable subpixel, arbitrary horizontal phase and free valid
   support after the correction. Use `ImpedePlayerMove`,
   `ScrollHandler`, `X_Physics` and the ordinary dry acceleration
   bound checked in E365. Check that the relaxation includes examples
   from the pinned E344 foot and nearby recovery.
2. Partition the remaining updates at each possible speed reset.
   In every uninterrupted block grant the strongest ordinary friction
   and the most favorable initial fraction with cap 40. The first
   15 updates after a reset can add held camera progress. Once normal
   scrolling resumes, include the most favorable fractional change
   and the ordinary allowance up to 112 camera pixels. For an east
   correction grant one pixel with no braking requirement. For a
   west correction grant the final movement update before the
   one-pixel correction. Both reset speed and refresh the hold.
   Compare the rightmost X for the 132-pixel separation by 6843.
   Keep the strongest surviving displacement and separation bounds
   at each elapsed update, with the terminal raw-cap requirement.
   Limit this relaxation to two million block transitions and
   250,000 retained pairs per elapsed update. Count any unfinished
   date separately.
3. If a date still passes, check the earliest resets its schedules
   require against the loaded X448–496 wall and dry vertical profiles.
   Grant all remaining horizontal phases. Try to exclude a schedule
   only when its actual probe order, vertical support or maximum
   forward motion rules it out. Permit fresh A after an actual
   shallow support and keep a distinct accounting of unsupported
   terrain changes. Limit the additional local geometry check to
   eight million updates and 350,000 states per layer. A surviving
   envelope remains a necessary condition and does not count as a
   reachable controller state. Record the exact contact or reset
   limits that an approach experiment would have to reproduce.
4. If an archived ordinary contact meets the surviving conditions,
   keep at most four exact roots. Reuse E363's checked shelf carry,
   with its 12-million-update and 450,000-state limits per root.
   A real modeled 6843 pass earns native replay of at most four
   controller histories and original-start pinned FCEUX verification
   of the strongest. Keep the original commands, controller 2,
   and all controller 1 rows outside the defined changes. A verified
   pass earns a separate source and World 8 timing comparison.

Keep raw calculations and unselected movie data under
`local/experiments/E375/`.

## Result

The calculation checks the pinned E344 carry and its recorded speed
resets. The first envelope completes **16,020** transitions. It grants
support at every usable height, friction 456/256 and starting force
255 after every reset. It uses all 15 held updates and the most
favorable fractional separation after the camera resumes scrolling.

| First contact | Best X with the required gap, deep or held floor | West-side-only stop |
| ---: | ---: | ---: |
| 6790 | **564.8125** | 562.8125 |
| 6791 | 562.3125 | 560.3125 |
| 6792 | 559.8125 | 557.8125 |
| 6793 | 557.3125 | 555.3125 |
| 6794 | 554.8125 | 552.8125 |

The first envelope leaves one contact date. At the leading 6790
deep foot, the extra motion loss after the initial recovery can be
at most **11.1875 pixels**. The exhaustive 570-check comparison of
reset blocks admits one schedule under that allowance and the camera
gate, **seven consecutive eastward corrections** immediately after
the first stop, followed by the uninterrupted run.

The first-contact assumptions are the A-released western departure
on or after 6782, the ordinary dry fall force 144, and a first
westward stop with no earlier reset. All 256 initial vertical
fractions give incoming 6790 foot samples from Y117 through Y128,
at downward speed 2 or greater before a shallow landing. Seven
consecutive eastward corrections keep the left probe beyond the
X448 brick and short of X480. Even the last possible pre-correction
position is X474.9375, below the left-probe threshold at X478.

An early east correction therefore needs a descending deep foot.
From Y117 at downward speed 2 with the most favorable phase, the
next four heights are Y119, Y121, Y124 and Y128. The fourth update
leaves the deep band before a fresh jump can take effect. Starting
on grounded Y128 offers a shallow foot or a rising jump on the
first update, with the left-side probe still short of the wall.
This rules out the required seven-reset sequence.

The envelope closes the remaining ordinary first-contact dates
6790–6794 from E370 without a wider approach search. Mutated terrain,
changed departure geometry and other route families are outside
this result. No controller or timing replay qualifies.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E375-four-two-late-gap-carry-envelope/envelope.py \
  | diff -u experiments/E375-four-two-late-gap-carry-envelope/evidence.json -
```
