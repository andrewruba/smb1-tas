# E226 · Measure the archived 1-1 outtake

R000 enters the bonus-room side pipe on 766, returns to the surface on 1048,
and starts playable 1-2 on 2486. The measured ending path needs a timer
write by 1816 to start 1-2 on 2465. E167's pinned flagpole approach reaches
the castle one update too late. E157 and E216 bound variations starting
from the already measured bonus-room exit paths.

The authors of [TASVideos submission 2361](https://tasvideos.org/2361S)
describe a faster local 1-1 setup from 2009 and identify a movie in the
release outtakes. All three retrieved versions of their release archive
contain the same outtake bytes. The outtake ends on input row 1037. It
branches before the first bonus pipe and uses a different last jump and
brake in the bonus room. The final published movie has a separate 1-1
route. Compare each to R000 from power-on, using neutral inputs beyond
the original end of the outtake.

## Bounded observation and continuation

Use the authors' [public release archive](https://sourceforge.net/projects/adelikat-tas/files/),
SMBwarpless-SubmissionPackage-C.zip, with the hashes fixed in observe.py.
The stock NES routine starts the sideways pipe through ChkPBtm and
then advances PlayerEntrance and EnterSidePipe during the transition.
E203 observed that earlier lateral alignment alone tied the side-pipe
start and subsequent control. A distinct archived approach matters here
if it changes the side-pipe or surface timing, or the restored movement
state. The checkpoint at 1086 compares against E216's conditional
X2669.5625 at speed 40.

Start both unmodified public movies and R000 in pinned FCEUX 2.8.0 with
NTSC and the original PPU. Observe completed frames 188–2510 for R000
and the published movie, 188–1100 for the outtake. Watch playable 1-1,
bonus-room side-pipe latch, playable surface, X/Y/speed/force at 1086,
flag contact, castle task, six-interval timer, and playable 1-2. Compare
both absolute timings and delays from playable 1-1. Keep checksums and
small checkpoint results under the experiment and raw archives/traces
under local/experiments/E226/.

If the outtake returns to the surface no later than 1048, compare its
full movement state to R000's at first control. If it is earlier or that
state differs, test up to two exact continuations from its playable
surface update. Copy either R000 or E167 controller-one inputs after
1048, relative to its surface return. Keep the outtake through its
last archived row, give neutral controls to first surface control,
and preserve commands and controller-two rows from the selected
sources. Score the actual 1-2 split through 2510. A verified earlier
playable split qualifies for a repaired full original-start run and the
calibrated axe and ending checks.

```sh
python3 experiments/E226-one-one-archived-outtake/observe.py prepare PATH_TO_RELEASE_ZIP
python3 experiments/E226-one-one-archived-outtake/observe.py replay
python3 experiments/E226-one-one-archived-outtake/observe.py catalog
```
