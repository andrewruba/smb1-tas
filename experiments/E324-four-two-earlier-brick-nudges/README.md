# E324 · Move the first camera hold to the earlier 4-2 brick wall

The E311 remake enters the correct source pipe on 7161 and the
World 8 pipe on 7711. The target is correct entry by 7160 and 7710,
then actual earlier playable 8-1 and the calibrated displayed axe.
The ordinary early source approach needs X564.125 with raw speed
40 and at least 132 integer camera pixels on 6843.

## Starting states and hypothesis

E321's pinned `playaround` uses the X352 wall, before the usual
X480 clip. Its west collision on 6737 leaves X342.9375/Y166,
camera X231 and raw zero. After a turn its first eastward response
comes at Y137 on 6747. It gets an interior Y144 floor on 6753,
then uses a fresh one-update A on 6754 to keep stepping right
without moving the camera. Its final nudge on 6760 reaches
X353.125, after which it carries 129 camera pixels. The raw-zero
6760 departure is already too late. Even instant running speed
would reach only X560.625 by 6843.

Use the original-start E311 remake, grounded at X275.5625/Y176,
raw speed 40 on 6707. Its uninterrupted gap jump lands on 6731 at
X335.5625. The verified left face has three rows and a lower
head-hit brick. A quicker gap landing or earlier side stop while
rising could leave time to enter the wall and make the interior
rebound earlier. Test the actual eastward steps, camera and pace
together. Read `JumpSwimSub`, `DoFootCheck`, `DoPlayerSideCheck`
and `ImpedePlayerMove` for the distinction between a west stop, a
descending foot correction and a rising side correction.

## Bounded comparison

1. From 6707 vary the gap takeoff on 6708–6712 and hold A for
   1–5 updates with Right+B. Verify the unchanged control against
   E311 and retain up to six distinct grounded Y176 starts
   between 6727 and 6733 with X at least 324 and raw speed 40.
   Prefer earlier support, then position and distinct acceleration
   forces. Use at most 10,000 native advances.
2. From each floor, try a fresh A in the first three updates, held
   for 1, 2, 3, 4, 5, 6, 8 or 10 updates. Up to the first turn
   use Right+B, B alone after takeoff, or neutral after takeoff.
   Independently begin a two-update Left pulse on takeoff plus
   1–5, then coast neutral. Keep the chosen A bit independent of
   all directions and retain both controller ports and commands.
   This is at most 2,160 schedules through 6753 and 115,000 native
   advances. Measure actual timer refreshes, first inward response,
   and first Y144 interior support. Compare X and camera against
   the E321 route, including before it first reaches its floor.
3. Subject to the pace bound, retain up to four distinct real Y144
   starts in the brick on or before 6751. Test no jump or a fresh
   one-update A on the first three updates. Test neutral, Right+B,
   or both directions with B for the first two updates before
   running Right+B. After reaching the X480 wall area, test a
   fixed one-update A on 6777, 6780 or 6783 to get back onto the
   shelf, plus the no-jump comparison. Stop on 6843. Use at most
   192 histories and 50,000 native advances in this comparison.
   Report the actual separation and the earliest pace-qualified
   state, with the ordinary +2 raw-speed allowance clearly marked
   where it is used only as a screen.

Independently confirm the strongest distinct original-start
contact in pinned FCEUX. An actual X564.125/132 carry or a
different qualified route earns the intended source-pipe and
playable 8-1 check. Store unselected movies and raw traces under
ignored `local/experiments/E324/`.

## Result

The 25 gap histories took 7,409 native advances and produced nine
eligible grounded states. The six selected starts produced 1,872
distinct wall histories in 83,399 advances. Of those, 86 had an eastward
nudge. The six batches yielded 26 distinct first Y144 support states
when counted separately by batch.

The strongest contact jumps on 6733, holds A for four updates, and
presses Left on 6734 and 6735. The camera stays on X231 through six
eastward nudges from 6744 through 6749. The first nudge is three updates
earlier than the public donor. On 6750 the first Y144 support leaves
Mario at X346.4375 with zero speed, also three updates earlier than the
donor. The collision on that update moves Mario one pixel west, leaving
115 integer pixels of separation.

For that support, even the pace screen's favorable +2 raw-speed increase
per update and free one-pixel advances where faster than ordinary motion
give at most X558.6875 on 6843, 5.4375 pixels short of X564.125. No measured
support passes the screen, so the conditional recovery and timing trials
were skipped. The early wall can produce the desired eastward corrections
but the tested contact takes too long to recover running pace.

Stock FCEUX from power-on matches all 2,048 RAM bytes on the 23 watched
updates from 6731 through 6753. Three sandboxed launches timed out before
producing samples. The same movie completed outside the sandbox. The
startup logs and the completed receipt are retained with the local traces.

[Selected movie](candidates/earlier-wall-contact.fm2) ·
[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E324-four-two-earlier-brick-nudges/try_wall.py run
python3 -B experiments/E324-four-two-earlier-brick-nudges/try_wall.py report \
  | diff -u experiments/E324-four-two-earlier-brick-nudges/evidence.json -
```
