# E439 · Carry the tied first 4-2 brick contacts to the shelf

R000 is the full-run reference. The pinned E311 movie first reaches the
descending brick foot at X473.6875 on 6789. E359 finds 22 tied movement
states at the same coordinate and camera X361, with only the leading
state saved. E316 tests five selected force phases at this same foot
from an earlier controller setup. Stock `DoFootCheck` calls
`ImpedePlayerMove`, which preserves the horizontal force and cached
speed when it applies the one-pixel correction. A different force or
facing may affect the next correction and the Y128 wall launch while
preserving position at the first foot.

1. Reproduce the E359 six grounded and seventeen airborne comparisons
   from its authenticated E311 start and 64 archived NES input phase
   preparations. Keep one controller path per distinct tied contact,
   within E359's 21 million movement checks and 500,000-state width.
   Verify the archived layers, leading state, and count of 22.
2. Playback the tied controller sequences with the inherited E311
   continuation and separately with Right on 6796 from E316's floor
   comparison. Keep every other row, both controller ports, the movie
   commands and opposing directions. Limit to 44 changes and 15,000
   native advances through 6796. Verify the unchanged trace and the
   first two corrections, then compare the 6796 horizontal, vertical,
   camera and collision state against all E316 floors, plus the pinned
   E318 and E294 floors used by E339. Report any omitted full-RAM state.
3. Score the inherited continuation for all distinct floor roots.
   For genuinely different live Y128 roots, also compare E318's early
   launch, that launch with B alone on 6813, and the E316-style
   Left+B preparation on 6797 with Right+B+A on 6798 and B on 6799.
   Limit the follow-up to 178 changed controller histories and 45,000
   native advances through 6843. Score sixteenths when first reaching
   usable Y112 support, and again at 6814 and 6843. The reference
   reaches X496 on 6814 and X563.5 at running cap with 132 integer
   camera pixels on 6843. A gain through 6843 needs the same 132
   pixels. Pin up to two useful witnesses from power-on.
4. The earlier source screen remains X564.125 at raw 40 and gap 132
   on 6843. A measured pass warrants a dedicated source continuation
   through the correct 47/0 latch on 7160, World 8 on 7710, playable
   8-1 on 7912 and the calibrated displayed axe. Keep bulk evidence
   in the ignored E439 directory.

## Results

The reconstruction reproduces all **11,801,248** E359 movement checks
and the peak layer of 358,358 states. It recovers all 22 NES controller
paths into X473.6875/Y118 at camera X361 on 6789. Mario is facing left,
moving right, and has raw and cached speed 38 just before the foot
correction. Fourteen force values run from 32 to 84 in steps of four.
Eight force values occur with both stored running values, 39 and 40.

The 44 native floor tapes reproduce all 22 contacts and their
one-pixel ejection to X472.6875. The two fixed falls produce 28
distinct live Y128 movement states on 6796. Twelve match the exact
E311/E316 floor samples used by E339, byte for byte. The remaining
16 floor states are outside that comparison. On the inherited fall,
the eight distinct larger forces reach **X479.5625 at raw 0**, with
force 112–140. Right on 6796 gives **X478.625 at raw 1**, with
force 64–92.

The 76 distinct floor continuations take **23,090 native advances**.
Every new neutral-floor tape with the inherited release reaches
**X496/Y112 on 6814** with force 208, then **X563.5 on 6843** at raw
40 and a 132-pixel camera gap, tying E311. Six of these tapes match
the original movie at every sampled byte from 6797 onward. Two
retain the different stored running value until their full-memory
rejoin on 6815. The earliest new Y112 support is X493.125 on 6813,
with a 127-pixel camera gap. No tested tape gains a sixteenth at
6814 or at the comparable 6843 pace and camera state. No branch
qualifies for an independent FCEUX candidate or a timing replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
experiment=experiments/E439-four-two-tied-corner-contacts
python3 -B "$experiment/contact.py" recover
python3 -B "$experiment/contact.py" carries
python3 -B "$experiment/contact.py" report | diff -u "$experiment/evidence.json" -
```
