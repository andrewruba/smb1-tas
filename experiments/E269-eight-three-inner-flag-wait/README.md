# E269 · Hold an inside 8-3 flag foothold to clock 242

R000 starts playable 8-4 on 15223. E028's verified direct 8-3 clip
grabs at Y164 on 14495 and reaches 8-4 at 15265 after three fireworks.
Its four fixed wait policies lose the inside alignment before clock
242. The later timing budget in E268 motivates a different finite
comparison of the inside footing. It has a different start and contact
geometry from E268's slower outer-lip return.

## Measured roots and model scope

Use the two exact E028 original-start FCEUX roots on 14492. The successful
clip is X3414.25/Y176 with raw speed 0, cache 1, and horizontal force
196. The failed deep approach is X3414.3125 with force 224. Both face
and move right. In `ImpedePlayerMove`, the sign of raw speed chooses
whether a side contact changes X and resets speed. Opposed directions
and directional filtering can change this sign and acceleration
remainder even when raw movement is small. An exact alternating input
sequence could retain a useful inside base pose beyond the original
fixed waits.

Translate the verified small-player E127 contact arithmetic by +256
world pixels. Verify the translation against the E025 loaded tile
columns and both pinned E028 traces through their first changed game
engine or 14498. Restart the exact A and vertical state when launching
from Y176. Combine only grounded states whose vertical fields are
irrelevant to future foot checks and are reset by a fresh jump, using
the E235 continuous-ground treatment. Check each root's full effective
one-update outcomes with and without this normalization.

Enumerate consecutive no-A movement on the Y176 floor within world
X3411 through X3418.9375. Use every effective grounded directional
and B class. The corridor restriction bounds this specific inside
retention, with departures left outside it. Starting on update 14511,
also allow every effective fresh A launch and up to three subsequent
airborne updates. Merge equivalent poses only on the same update
with the same launch age. Score direct grabs through 14538, the
last original-phase update at clock 242. Allow at most 350,000 live
states and 12 million modeled advances per root. Record any capped
coverage. An ordinary direct grab at Y162–164 still has to pay its
castle-walk cost. A rising Y165–167 grab with rightward movement is a
separate target for next-update castle task 2.

Replay at most four distinct leading direct grabs from each parent
through playable 8-4 or 15500. A leader may be a diagnostic later
grab. Compare the observed clock, task 2, timer write and correct
playable section. A candidate that advances the section earns a pinned
original-start displayed-axe and ending check. Keep the shared source
unchanged and bulk model/replay output in ignored
`local/experiments/E269/`.

## First model pass

The translation matches 17 adjacent FCEUX updates across the two
movies. All 60 single-update tests agree with the floor normalization.
Both model arms complete every layer through 14514 and hit the
12-million-advance cap during 14515. Neither finds a direct attachment
in the covered prefix. The incomplete terminal layers and their exact
state counts stay in the compact first-pass evidence.

## Complete the remaining window with a position bound

Check the first two solid/air side probes at every reachable ground X.
At Y176 both feet land on the continuous floor. Within the constrained
inside band, a right-side obstruction is present and the left probe is
in air. Starting at raw zero, the terminal raw speed stays nonpositive.
A negative nominal step moves west without a correction. A nonnegative
nominal step advances up to two sixteenths before the one-pixel west
correction. Each retained wait therefore loses at least one sixteenth.

With at most 53 sixteenths of west travel available from the farther
branch, bound the cache attained from raw zero and two units of
acceleration per update. Calculate the four-update A profiles for
each remaining cache and all possible release patterns. Before the
minimum X3414 shaft alignment, no head probe is solid at the first
three rising heights. Even grant zero starting raw speed and ignore
all westward collision corrections during the rise. Use the earliest
allowed launch to bound its X before the last rising sample in the
Y162–167 band. The arithmetic applies only to waits that remain on
the specified floor corridor, without another horizontal or vertical
movement source. Keep the first-pass evidence intact.

## Result

The grounded corridor allows at most cache **13**, even with ideal
two-unit acceleration to the west. Every possible A sequence from
these cache values samples Y172, 168 and 164 on its first three
updates. The fourth is Y160 or Y161. At Y164 the early bound reaches
at most **X3413.9375** from the farther branch, falling **1/16 pixel**
short of the first allowed shaft alignment. The other branch is
1/8 pixel short. Those positions already grant every rising update
its maximum eastward acceleration and omit the actual side ejections.
Any later launch spends at least one additional sixteenth before its
rise. The proof covers the remainder of the 14511–14538 launch scope
after the 24 million bounded model advances. No candidate earned a
new emulator replay or timing measurement. Leaving the inner corridor
and returning with a different support remains outside this result.

[First-pass evidence](first-pass.json) · [Position bound](position-bound.json)

```sh
python3 -B experiments/E269-eight-three-inner-flag-wait/inside.py clip model
python3 -B experiments/E269-eight-three-inner-flag-wait/inside.py deep model
python3 -B experiments/E269-eight-three-inner-flag-wait/bound.py \
  | diff -u experiments/E269-eight-three-inner-flag-wait/position-bound.json -
```
