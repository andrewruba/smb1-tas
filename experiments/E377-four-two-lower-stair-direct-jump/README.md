# E377 · Bound direct jumps from the earlier 4-2 warp-room stairs

E122 and E311 take the World 8 pipe on 7711 and start playable
8-1 on 7933. An equivalent World 8 latch by 7710 can start
playable 8-1 on 7912. A useful direct stair route first needs the
X766 inner side, live entry into the chamber at X784 or farther
east, and warp control 6. Score actual playable 8-1 and the
calibrated displayed axe in pinned original-start FCEUX.

## Starting states and hypothesis

E347 covers one dry jump from the Y64 stair. E252 confirms
X759.375/Y48 and E376 separately follows the Y48 reland family.
The loaded staircase also supplies Y80, Y96 and Y112 supports.
An earlier launch could line up the Y37–39 phase farther east
while the roof side is above the side probe. E072 gives a finite
input comparison near the Y96 approach and leaves other holds
and lower support classes open.

Check the retained original-start E310 four-tap movie, including
its Y128 support on 7510, Y96 support on 7522 and Y64 support on
7534. Use the E025 map and its pinned full-RAM observations to
check the actual top rows and side order. E072's original approach
also supplies X702.0625/Y96 at speed 40 on 7526. Treat an
unobserved launch pose as a granted state in the bound.

## Verification bounds

1. Check the movie and trace hashes for the staircase and
   preexisting shallow contacts. Verify the loaded stepped
   terrain, wall, player head and small feet, and the order that
   commits a shallow landing before either side. Use the actual
   friction and gravity tables. Derive the cap-approach launch
   ceiling from each exposed next step. On Y80, Y96 and Y112,
   the approaching east face starts at player X723, X707 and X691,
   respectively. Grant the cap while still west of that face.
   Also compare a farther-east support with nonpositive raw speed.
   Grant all positions up to one sixteenth before that step's
   inward probe, X734, X718 and X702. Charge only ordinary
   acceleration from raw zero there. Check whether an ordinary
   first arrival from the west could already pass that inward
   probe. Record any start outside the checked scope explicitly.
2. Calculate the three dry classes with A held 1–32 updates for
   each of Y80, Y96 and Y112. Each vertical sequence lasts at
   most 64 updates, for a maximum of 18,432 vertical checks.
   Include the maximum positive air pace for each class and
   timing of the first possible head sample. If a head bonk
   could be useful, report it as an unclosed scope and keep
   the specific launch and obstacle that would need a new test.
3. Separate arcs that miss an earlier descending Y32–36 roof
   support from arcs with an apex in Y37–39 or deeper. Use an
   optimistic raw-40 crossing onto the foot, sign-compatible
   one-pixel corrections, and the slowest admissible descent
   for any deliberately generalized contact. For a Y37–39
   apex, compare the retained vertical dates against the
   full-speed reach of each launch class before the Y40 side
   activates and at the first nonascending foot sample.
   Verify that withdrawing from the deep foot or dropping to a
   preceding support does not invalidate a stated entry bound.
   Record the best X at the first ordinary Y48 side sample,
   with X766 as the next-test threshold. Allow at most 100,000
   represented approach and geometry calculations. An
   unavailable terrain sample or a deeper support needing a
   second fresh jump remains outside this single-launch scope.
4. If the granted envelope reaches X766, retain the exact
   class, launch range and vertical dates and define an
   independently bounded controller comparison before trying
   changed inputs. If it misses, document the deficit from
   pinned observations and the reproducible calculation.
   Leave all existing controller movies unchanged and keep
   any raw evidence under ignored `local/experiments/E377/`.
