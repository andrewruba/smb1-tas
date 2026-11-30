# E529 · Miss the wide 4-2 pipe's first shallow foot by a fraction

R000 is the timing reference. E435's gap-133 route takes the
correct source on 7161. Moving Down to 7160 latches 47/0
initially, but saves +2 scroll and loads 66/8 during descent.
E424 bounds ordinary movement from the earlier shelf without
a new hold. E450 reaches the gap-131 camera boundary after the
pipe approach. This comparison tests a different actual terrain
contact on the wider route before its ordinary brake.

## Starting state and bounds

Use E435's original-start movie for the input tape and E286's
authenticated gap-133 replay through 7149. The prefixes agree
through that update. At 7143 Mario is X1313/Y98, raw 40, already
falling at four pixels every update. At 7151 the E435 movie
touches the pipe with only its right foot at Y130. Its left
foot is still in air. Small Mario's right foot is X+12, and
the first solid pipe column starts at X1344. Retaining X at
most 1331.9375 on 7151 skips that shallow contact. Crossing
the same boundary on 7152 instead will test the Y134 deep foot
and may provision a real camera hold. Check stock movement,
collision, side-mask and descent order from the verified source.

1. From the pinned 7143 state, compare all eight horizontal
   and B masks through 7151 in E210's exact ordinary air
   recurrence. All tracks continue falling at speed four
   and move east in the clear corridor. Preserve the actual
   starting force and integer camera gap. Check the recurrence
   against the pinned E286 and E435 fields. Keep exact X and
   movement state, within 300,000 transitions and 40,000 states
   per date. Find the furthest attainable position missing the
   7151 foot and the best move into the tile on 7152. Alongside
   the reached state, bound recovery from a 7152 first west
   reset, granting all favorable preterminal east corrections
   and two raw units of acceleration per update. Keep the
   terminal foot before any correction. The actual input and
   recovery bounds both start at the measured X, not an offset.
2. Export the highest reachable miss and one neighboring
   control retaining the shallow foot, as actual controller
   rows on the E435 movie. For the miss, compare a single
   Left+B on 7153 to seek an opposite correction, then Right+B.
   Replay from power-on in pinned FCEUX through at least 7163.
   Use the read-only instruction observer to check whether
   the 7151 probe misses and the 7152 probe really resets.
   Keep a selected actual new contact if confirmed.
3. From the ordinary 7151 shallow support, use the verified
   dry vertical recurrence and all speed classes to bound an
   immediate fresh A before an attempted 7160 latch. The
   loaded corridor above the lip is open. Measure one fresh
   A1 on 7152 from the pinned wide movie through its actual
   return or 7176. Use no more than four changed original-start
   movies and 29,000 total advances for both phases. A genuine
   qualifying mouth earns safe Down, 47/0 through descent,
   World 8 by 7710, playable 8-1 by 7912 and calibrated axe.
   Preserve commands, simultaneous directions and both ports.
   Keep bulk traces under ignored `local/experiments/E529/`.

## Results

The control reproduces all eight exact air movement updates
through the single-foot landing. The bounded search checks
3,928 input effects and retains 343 motion states on 7151.
It finds 73 misses, including one at **X1331.9375**. One
sixteenth farther east, the selected neighboring movie lands
at X1332.0. The additional 584 next-step comparisons identify
the furthest actual projected first west correction.

In the [saved movie](candidates/wide-miss-east-correction.fm2),
the right foot misses on 7151 at Y130. On 7152 the depth-six
right foot makes the first west correction at **X1333.375/Y134**,
camera X1201, raw speed zero, and the right bit blocked. Left+B
on 7153 moves a sixteenth west before the depth-ten east
correction, ending at **X1334.3125/Y138**. Camera remains X1201.
The pinned FCEUX instruction trace distinguishes both deep
probes from an ordinary landing. The retained movie keeps 47/0
through 7176 and has no source latch.

Even from the favorable pre-contact X1334.4375, allowing the
west correction and every favorable preterminal recovery gives
at most **X1340.5625 on 7160**. The alternate immediate A1 from
the normal 7151 support matches nine stock vertical updates and
is still at Y100 on 7160. The earliest free downward return to
Y128 or deeper across all dry classes is 7172. The four changed
original-start replays use 28,704 gameplay updates. Neither
contact change produces a qualifying early source or 8-1 split.

```sh
set -o pipefail
experiment=experiments/E529-four-two-wide-one-foot-miss
python3 -B "$experiment/foot.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
