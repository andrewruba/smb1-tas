# E242 · Vary the clip exit from the exact 4-2 remake state

R000 starts playable 8-1 on 7933 and finishes on displayed frame 17,868.
E122 and the E236 remake enter the correct source pipe on 7161 and
World 8 on 7711. A correct source latch by 7160 could carry the observed
warp-room route to 7710 and test playable 8-1 on 7912. Measure the actual
split and calibrated displayed axe from power-on before counting a saving.

## Starting state and bounded input comparison

Use the exact E236 remake through 6796. The movie and full-RAM observation
are already pinned by E237. At the deep clip Mario is at X479.5625/Y128,
camera X361, raw speed 0, cached speed 2, horizontal force 96, facing and
moving left, collision mask 253 and side timer 16. The unchanged movie
reaches X563.5 on 6843 with 132 integer pixels of camera separation. It
needs X564.125 with at least 132 pixels for the ordinary source approach.

The verified game code applies friction before the grounded direction update.
With Left blocked, simultaneous Left and Right can preserve an opposing face
while Right affects speed and force. The new force and cached speed can change
whether a side correction runs, when Mario regains Y112 support, and what
acceleration remains when the camera hold releases. E200 used different
starting force and cache. E237's original native remake was still on the
title screen, so its planned exit comparison did not run from the force-96
clip. Its pinned follow-ups changed the clip approach, then kept the old exit.

Run the 160 E204 exit schedules with fresh A on 6797 or 6798, held for one
or two updates. Vary all four horizontal masks with B before takeoff and
on the first two jump updates. Continue Right+B through 6820, then keep
the exact remake inputs. Preserve controller 2, movie commands and every
row through 6796. An early mirrored input must keep both direction bits.

Replay the unchanged movie and all changed movies from power-on in pinned
FCEUX 2.8.0, NTSC and original PPU. Require the exact E237 full state at
6796 and the unchanged movie's full trace through 6843. Record every
Y112 support on 6806–6820, and the actual position and camera on 6843.
The maximum is 161 replays through 6843, with at most three simultaneous
emulator processes using separate runtime directories. For distinct open
supports, apply the E200 ordinary acceleration relaxation with a total
ceiling of two million advances, retaining any incomplete group explicitly.
A measured or projected qualifying pace earns a separate actual source
entry comparison. Local traces and trial movies stay under
`local/experiments/E242/`.

```sh
python3 -B experiments/E242-four-two-remake-clip-exit/compare.py check
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E242-four-two-remake-clip-exit/compare.py run
python3 -B experiments/E242-four-two-remake-clip-exit/compare.py report
```

## Single-emulator replay fallback

Three parallel original-start FCEUX processes timed out in the first batch.
Keep their logs and the completed runs. Run the same 160 schedules in one
pinned FCEUX process. Play the unchanged remake from power-on through
6796, stop movie input, and save that emulator state. Restore the state
before each schedule and supply both controller ports from its FM2.
Require all 2 KiB of RAM at the restored root to match the original-start
archive. Run the unchanged suffix first and last and compare every frame
with the direct archive. Compare every available completed cold replay
with the corresponding branched history, including simultaneous inputs.
A leading changed result also earns an independent cold movie replay.
This fallback uses the same input rows and takes at most 14,410 gameplay
updates in one process, including the original-start prefix.
