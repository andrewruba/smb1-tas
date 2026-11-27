# E070 — Jump directly from the 8-4 second-room arrival pipe

## Hypothesis and objective

Parent R000 is the original-start 17,868-frame warps movie. In the second room
of 8-4, active control returns at 15917 at X1848/Y144 on the arrival pipe.
R000 uses a short acceleration hop on that same pipe, reaches the lower
floor at 15954, and jumps again on 15955 to reach the next pipe. It reaches
the raised-pipe entry at 16184 and the playable fish room at 16354.

Keeping the first movement on the arrival pipe may allow a running jump
directly to the following pipe at X1952–1983, removing the intervening
Y176 floor contact. The arrival pipe at X1840–1871 supports Mario through
integer X1868. The next pipe has top Y160 and supports Mario at Y128,
with possible foot overlap at integer X1940–1980. The desired contact is
Y128 with forward speed and a spatial lead or changed enemy phase that
survives to the later raised pipe, including any cost of rebuilding jumps.

This differs from the E038 searches after 16070 and from the E044 recovery
after the first Paratroopa. E034 and E037 tested the first castle room
opening or final-room opening, with different supports. E046's source
audit finds that the later Y128 pipe near X2300 by itself is still too
far from the raised pipe despite a maximum-held jump. The earlier
departure is tested because a changed route may create a leading or
different contact before that fixed approach.

The relevant pinned routines are `PlayerEntrance` (active control and
pose), `CheckForJumping`, `X_Physics`, `OnGroundStateSub`,
`JumpSwimSub`, `PlayerBGCollision`, `LandPlyr` and
`HandlePipeEntry`. Ascending and descending cases switch gravity
differently even when A stays held. Piranha collision and the landing
frame remain emulator questions. See [E038](../E038-raised-pipe-input-beam/README.md)
for the measured 1/16px shortfall and [E044](../E044-upstream-paratroopa/recovery/RESULTS.md)
for preserved later support states.

## Fixed bounds and scoring

Branch after consuming R000 frame 15917. Limit changes to controller 1 on
15918–15976. Each history starts with one of five departure schedules:

- Right+B on every update.
- Left+Right+B on 15918 then Right+B.
- Left+Right+B on 15918 and the same running start, with alternating
  Left+Right+B and Right+B from 15928, 15930 or 15932.

Retain one no-A departure per schedule. For each schedule, try a first
fresh A on every update 15936–15946, holding 1, 5, 9, 13, 17, 23 or 32
updates, clipped at the edit endpoint. Try with or without a Left+B
facing preparation on the immediately preceding update. Starting at launch,
use Right+B with the specified A hold, including on any launch that proves
too late. At 15977 restore the original input schedule exactly. All
controller 2, reset commands and movie headers are preserved.

The native V3 config has 775 changed histories, the automatic baseline and one
restoration control. All end at 16420. The bounds are 406,748 frame updates
and 23,280 full event-context snapshots. Score the first correct playable
fish-room frame, requiring world 7, level 3, mode 1, task 3, engine 8,
castle type 3, selected pointer 101, entrance 12 and player X page 12.
Also retain the arrival-pipe leap, lower-floor and following-pipe support,
and entry into the correct raised pipe. A leading support state may justify
a separately defined continuation if the inherited suffix fails later.

R000 supplies the exact same-start reference at 16354. An earlier verified
room requires repairing through the fish turnaround, water and calibrated
displayed axe before 17868. A local checkpoint alone is not a finish gain.
The stock game, pinned runtime and bounded input harness stay unchanged.

```sh
python3 experiments/E070-second-room-pipe-departure/pilot.py
python3 experiments/E070-second-room-pipe-departure/pilot.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E070/generated/arrival-pipe.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E070/generated/arrival-pipe.json \
  --out local/experiments/E070/arrival-pipe-001
```

Keep the large native outputs under ignored `local/experiments/E070/`.
The SMB1 setup, game source, frame rules, current records, E006 hypotheses
and acceleration reference govern the experiment. Check the pins and commit
the definition before gameplay.

## Native result and independent replay

All 776 logical episodes completed, with one restoration control and
406,748 updates. The preparation builds a grounded high-jump cache at
X1866.875/Y144 on 15941. Launching on 15942 with A held 13 updates lands
directly on the next pipe at X1945.0625/Y128 on 15975 with speed 40.
Six histories obtain the direct pipe landing without a lower-floor stop,
on 15975–15981. The stock line used the lower floor at 15954 and grounded
the same next pipe first, on 15971 at X1941.0625/Y128.

The furthest direct landing at 15976 is X1950 with speed 40, 3.5625px
behind R000 at that frame. The earliest-support witness is 6px behind at
15976 and enters the death routine at 16045 with its inherited later
inputs. The fastest-X support stays live through the test horizon but
does not enter the correct raised pipe. Only baseline reaches the
raised pipe and begins the fish room by 16420. Neither alternative support
creates a positive X margin before the known raised-pipe approach.

The exact earliest-support export is selected for one FCEUX replay to
16420, from the original start. Compare every recorded field the timing
worker shares with the native snapshots, including transition into and
out of the new jump. This is a read-only verification of the selected
history and its actual section result. It is not a full-run time.

```sh
python3 scripts/measure_timing.py --limit 16420 \
  --movie experiments/E070-second-room-pipe-departure/candidates/arrival-pipe-direct.fm2 \
  --out local/experiments/E070/arrival-pipe-fceux-001
```

The minimum-A donor provides an independent gameplay comparator for the
same later pipe. Its authors describe crossing the intervening gap using
two Paratroopas. The existing E065 original-start trace also retains a
later third-Paratroopa bounce, near the left side of the raised pipe.
It costs substantially more than the baseline when measured from each
run's playable second-room start. Compare exact retained states and the
actual third-room readiness, using the unchanged E065 archive.
[TASVideos #7094S](https://tasvideos.org/7094S)

Pinned FCEUX completed the 16,420-frame original-start replay. All 456
compared fields across 24 active frames agree with the native witness.
They include the grounded 15941 position, the 15942 ascent and the
15975 landing at X1945.0625/Y128. The fish room is absent through the
replay limit. The witness confirms the route and the failure to carry it
through the unchanged later inputs.

The archived minimum-A replay starts this room at 32256 and the fish room
at 33120, an elapsed 864 frames versus R000's 437. At 32915 the last useful
Paratroopa is X2435.5/Y142, and on 32916 its slot changes from ID 14 to 0
as Mario's vertical speed changes to −4 at X2423.0625/Y123. These are
consecutive completed-frame observations consistent with a stomp. The donor
then enters the raised pipe at 32950. An exact 34-update continuation would
need that bounce by 16149 to enter by 16183. At 16149 R000 is X2386.0625
and its corresponding Paratroopa is around X2461/Y146. A different actor
phase or cheaper ascent would require its own test.

Check the retained timing and positions with
`python3 experiments/E070-second-room-pipe-departure/catalog.py`.
No calibrated finish improvement or faster playable section was verified.
