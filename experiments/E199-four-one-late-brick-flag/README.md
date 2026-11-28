# E199 · Use the late coin brick to approach the 4-1 flag

R000 starts playable 4-1 on 3981 and 4-2 on 6584, then
finishes on 17,868 displayed frames. Its low flag grab on
5424 is at Y164. Castle task 2 starts on 5550 and the
six-interval timer is written on 5923. On this loading path,
a write by 5914 predicts playable 4-2 on 6563. Score the
actual next playable split and check the displayed axe and
ending from power-on in pinned FCEUX for any improvement.
[E043 replay](../E043-screen-edge-ending/low-contact-source.md) ·
[E054 timing](../E054-route-prerequisite-audit/ending-clock/README.md)

## Use the brick beyond the staircase

On 5350 R000 is at X3420.5/Y64 on the last staircase, with
raw and cached horizontal speed 40. Its next long jump
passes the late brick while Mario is around Y54. The parsed
terrain contains a multi-coin brick (`$58`) at X3520/Y144.
Skipping or shortening that final stair jump could let Mario
land on the brick at Y112. A fresh jump or a run-off from
that support changes the descending height near the flag.
The brick and baseline poses come from the pinned E025 and
E043 observations. The object is identified by `prg.asm`
`BrickWithCoins` and `PlayerHeadCollision`.

At the pole, `DoFootCheck` tests the left and right feet
before the side probe. `LandPlyr` snaps Y down to a block
boundary and clears the vertical speed and force. A side
correction can clear raw horizontal speed without clearing
its cached value. A fresh A on the next grounded update
uses that cache in `CheckForJumping`. From Y176 the running
jump can reach Y166 on the second update, where the usual
walking jump instead samples Y168. The pole still needs
integer X3590–3593 at the side sample. If the direct grab
occurs at Y165–167 with rightward moving direction, the
next automatic foot check can take the impedance path and
clear the right-collision bit, starting the castle task early.
E043 bounds the
distinct high-grab screen-edge route and has no measured
controller attempt at this low contact.

## Fixed native comparison

Branch after 5350 of the pinned original-start R000 movie.
Use Right+B through 5420. Compare no A, and a fresh A on
5351–5366 held for one through eight, ten or twelve updates.
For each policy also try one Left-only update on 5351
where it does not replace its A edge. Preserve controller 2,
the original movie commands, and all other rows. Run the
312 distinct changed histories through 5440 with one direct
and one restored R000 control, for at most 33,610 native
advances.

Observe actual Y112 brick support, clock, near-base Y176
ground, the cached speed on that update, and the first
direct flag grab. Keep events and raw snapshots under
ignored `local/experiments/E199/`. If brick support is
reachable, take at most eight distinct support states into
a separately defined run-off and jump comparison. Select
by support frame, X, raw and cached speed, direction and
position fraction. An ordinary low grab earlier than 5424,
a Y165–167 contact, or a different ending state earns
original-start FCEUX section timing and, if the split is
earlier, a calibrated full-run replay.

```sh
python3 experiments/E199-four-one-late-brick-flag/scout.py --check
python3 experiments/E199-four-one-late-brick-flag/scout.py
```

## Follow the measured brick landings

The first native batch completes all 312 changed histories and
the direct and restored comparisons. Twenty-three changes land
at Y112 on the brick with raw and cached speed 40. The earliest
support occurs on 5386 at X3510.5. A later landing at X3532.9375
on 5395 reaches the flag base at X3586.9375/Y176 on 5417 with
raw speed zero and cached speed 40. The preserved cache makes
the running-height jump available despite the stop. Its position
is 3.0625 pixels short of the first valid shaft sample before
the new jump. No changed scout reaches engine 5.

Take one observed full-speed support per frame, preferring the
furthest X. Use the earliest four and latest four distinct
support frames. Starting after each measured support, compare
a run-off and fresh A from one to eight updates later held for
one, two, four or seven updates. Use Right+B through 5426, with
the option to replace the first update after support with Left
or B alone if that does not replace the jump. Finish on 5440.
Keep the first near-base floor and its running cache, and the
first flag grab from either engine. This is at most 99 policies
per root before deduplication and 79,952 advances across
eight roots, including the direct and restored controls.

From the measured X3586.9375 stop on 5417, also try A on 5418
with every pair of horizontal masks on 5418–5419, holding A one,
two or three updates. Put Right+B on the remaining updates
through 5426. These 48 policies directly test the running-height
launch from the cached stop. Record Y and X over the first two
updates, and any genuine grab through 5440. This batch is limited
to 6,567 advances including controls. Independently verify the
early brick, cached stop, and any new competitive flag contact.

```sh
python3 experiments/E199-four-one-late-brick-flag/follow.py --check
python3 experiments/E199-four-one-late-brick-flag/follow.py
```

## Verified geometry and bounded continuation result

The [earliest brick support](candidates/early-brick.fm2) reaches
X3510.5/Y112 at running speed on 5386. The [cached stop](candidates/cached-floor.fm2)
reaches X3586.9375/Y176 on 5417 with raw speed zero and cache 40.
Pinned FCEUX 2.8.0 independently confirms each from power-on
and matches 12 native full-RAM snapshots per movie.

The eight brick batches complete 728 changed controllers.
Their 400 ordinary flag grabs are all engine 4, with the
earliest on 5418, including a grab at Y84. The separate
48-history cached jump batch
reaches the desired Y166 on 5419, with the best X3587 still
three pixels short of the shaft. Its earliest later grab is
ordinary at Y140 on 5429. No input reaches a direct engine-5
grab through 5440. Neither arm qualifies for new playable
4-2 or calibrated finish timing.

The initial cached batch rejected a milestone that was
already true when playback branched. The completed repeat
removes the redundant floor milestones for that batch and
uses the same 48 inputs and update budget. Its failed run
report and the two successful emulator traces are pinned
in the [compact evidence](evidence.json).

```sh
python3 experiments/E199-four-one-late-brick-flag/follow.py --cache-only
python3 experiments/E199-four-one-late-brick-flag/catalog.py \
  | diff -u experiments/E199-four-one-late-brick-flag/evidence.json -
```
