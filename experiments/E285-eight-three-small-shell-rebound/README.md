# E285 · Find a Small Mario rebound into the middle 8-3 gap lip

The E283 archive verifies Fire Mario's 19-update rebound from the
X2192 Koopa into interior Y192 support at X2078.4375. Small Mario
uses the same floor and lower side probes, but the enemy box differs.
E282 puts the same actor at different depths while falling west. The
camera prevents the observed catches. Determine whether a better
camera and approach could use those actual shell positions at a
shallower player height, or needs the exact donor height Y204.

## Defined arithmetic comparison

Use the pinned original-start E282 shell samples on 14036–14041
and the E283 donor's adjacent 28178–28197 frames. Use the loaded E025
terrain at the X2048–2079 gap. Compare the shared player movement
arithmetic against the donor from the observed stomp onward. In this
section the additional upright head and upper side samples must be
clear or give the same resulting pose before treating the arithmetic
as a comparator. Whole-player enemy contact is separately sized.

At each archived shell position grant Mario a successful descending
stomp on the following update while keeping the actor visible. Place
the Small Mario enemy box within the actual horizontal and vertical
overlap. Grant each exact X in sixteenths from X2053 through
X2058.9375, post-stomp Y197–200 or Y204, eastward raw speed 24, 32,
36 or 40, facing right or left, and a horizontal force in steps of
64. Start with vertical speed −4 and falling force 144. Compare
two retained vertical velocity fractions, 0 and 112, and every
position fraction, keeping one representative for each vertical
trajectory's sequence of sampled Y and ascent or descent. This
arithmetic does not establish that Mario can reach the starting
box, speed or fractions with the same camera history as E282.

Use Right until the first foot response that stops horizontal
movement, Left once, then neutral through the invalid-foot band.
Use Right or Left+Right on the first nonnegative Y192–196 sample.
Require X2078 or farther east at the first Y192 support, an active
left-side probe, and at least two following supported rightward
updates. Compare shell ages, player height and minimum demonstrated
raw speed. Stop any single rebound after 24 updates, and the full
comparison at two million modeled updates. Use zero new controller
movies in this arithmetic arm. An actual Mario-and-shell catch and
later 8-4 timing are separate measurements.

## Complete the comparison with exact state reuse

The first uncached pass reaches two million modeled advances partway
through raw speed 32. It finds conditional Y192 supports from Y197,
Y198 and Y199. Repeat the same root and controller choices with a
bounded cache keyed by the complete modeled pose and input. Count
only newly evaluated movement steps against the two-million ceiling.
Record the number of reused evaluations and any incomplete root.
Compare a selected successful pose with the archived E284 actor and
player positions when its pinned replay is available. This last check
uses the same collision-box geometry and adds no gameplay.

The cached pooled pass also reaches the ceiling during raw speed 32.
It reuses 37,198 steps. Complete the existing root domain by giving
each of the four initial raw speeds its own two-million-step limit.
Retain the pooled comparison as bounded evidence. In the E284
comparison use the saved enemy box from the actual update, requiring
zero enemy offscreen mask and the collision routine's even frame
counter. A box overlap under the conditional player placement only
locates the available update. It leaves horizontal approach, vertical
fall and the actual bounce to be measured.
