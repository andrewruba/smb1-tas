# E322 · Measure flamexx’s 1-1 full flagpole shortcut

R000 starts playable 1-1 on 196 and playable 1-2 on 2486. Its Y164
flag grab on 1288 starts castle task 2 on 1414 and writes the six-tick
ending timer on 1817. The existing earlier targets are timer 1816 and
playable 1-2 on 2465. E060's adapted Destroyer3886 donor reaches a
Y166 grab on 4401 and starts castle task 2 the next update, after a
Koopa-assisted entry into the lower floor. The new demo may show
different geometry or setup cost. [E060 comparison](../E060-full-flagpole-donor/README.md)

## Fixed original-start observation

Replay flamexx's `ffpg 1-1.fm2` from power-on. The public file contains
13,249 controller rows and declares NTSC, the verified PRG0 payload
checksum, original PPU and one connected gamepad. Its only Start is
on row 35. There is no savestate or reset command. The downloaded
FM2 body has SHA-256
`ba82e889eb37f522a9c932a7a5dd91e13d4b21c8265d83a343f5f3b12c71990e`.
Use a byte-identical `.fm2` copy with no changes to either port or to
the title timing. [Public upload](https://tasvideos.org/UserFiles/Info/638765172873583884)

Use pinned FCEUX 2.8.0, NTSC, original PPU and the pinned ROM listed
in `toolchain.json`. Record full after-frame RAM and the existing
read-only event hooks on 1–8000. This is one fixed input history and
8,000 emulated updates. A startup timeout before any observation may
be retried with the same movie and a fresh output directory. The last
non-neutral controller row is 5735. Score the first correct playable
1-2 and its elapsed time from the first playable 1-1. If the movie
does not reach an event in the window, report the last verified state.

Find flag attachment, the preceding useful footing or bounce, the
first forced Right, collision bit 0, task 2, the clock and fireworks
count, the task 4 six-tick timer write, and playable 1-2. Record X/Y,
signed motion, camera, size and any relevant actor. Use the captured
hooks and source to explain the contact, with observed transitions
and inferred instruction paths identified in the result. Compare
with archived pinned E060 and R000 without replaying them. An earlier
playable 1-2 requires a complete category-matched movie and an
original-start replay using E001's displayed axe calibration before
it can count as a run improvement. This measurement uses the public
demo as published, with a route transfer reserved for separate scope.

```sh
mkdir -p local/experiments/E322
cp local/reference/flamexx-638765172873583884.download local/experiments/E322/flamexx.fm2
shasum -a 256 local/experiments/E322/flamexx.fm2
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E322/flamexx.fm2 \
  --out local/experiments/E322/fceux-001 --start 1 --end 8000
```

Keep the movie copy, run receipt and raw traces under ignored
`local/experiments/E322/`. Retain compact observations and hashes here.

## Verified timing

One pinned FCEUX playback from power-on completes all 8,000 planned
observations with the byte-identical public movie. Both comparison
traces come from the existing E060 archive.

| Movie | Playable 1-1 | Flag grab | Castle task 2 | Grab to task 2 | Six-tick timer | Playable 1-2 | Elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R000 | 196 | 1288 | 1414 | 126 | 1817 | 2486 | 2290 |
| E060 adapted Destroyer3886 | 196 | 4401 | 4402 | 1 | 4660 | 5319 | 5123 |
| flamexx public demo | 196 | 5735 | 5737 | 2 | 5945 | 6617 | 6421 |

The demo starts playable 1-2 **4,131 frames later than R000** and
1,298 later than E060. Its timer misses the conditional 1816 gate by
4,129 frames. At the grab its clock is 175, and task 2 sets the
no-fireworks counter to `$FF`. Full-run timing remains unmeasured.

## Verified contact and setup cost

The demo travels over the surface and approaches the flag as upright
Fire Mario (`$0754=0`, `$0756=2`, `$0714=0`, `$0499=0`). In slot 1 the
Green Koopa spawns at X1712.5/Y184 on 1300, moving left at raw −8.
It reaches X1410.5/Y194 in the pit on 1904. On 1905 the contact bit
sets, the Koopa changes from falling state 1 to state 4 with interval
timer 16, and Mario's vertical speed changes from +4 to −4. The Koopa
revives on 2231 at the same X/Y with raw +8. It then advances east at
0.5 pixels per update for 3,501 movement updates to X3161 on 5732,
staying at Y194. The byte arithmetic in `EnemyToBGCollisionDet` and
`SubtEnemyYPos` explains how the walking enemy can pass through terrain
at that height. Y194 plus 62 wraps to zero and skips the background
checks. [Verified source](../../external/smb1-disassembly/src/prg.asm#L11636)

| Frame | Mario X / Y after update | Observed interaction |
| ---: | --- | --- |
| 5731 | 3157.0625 / 165 | Right foot sees `$61` and the base pushes west |
| 5732 | 3158 / 169 | Leftward movement gives a one-pixel eastward foot correction |
| 5733 | 3159 / 173 | Eastward foot correction, then the Koopa contact bit sets and vertical speed becomes −4 |
| 5734 | 3158.125 / 169 | Right-side `$61` sample pushes west |
| 5735 | 3161.0625 / 166 | Lower-right shaft `$25` contact at pre-snap X3158.0625, rising at raw −3 |
| 5736 | 3162.0625 / 166 | First forced Right retains leftward moving direction and clears collision bit 1 |
| 5737 | 3161.125 / 166 | Second forced Right changes moving direction and clears bit 0, advancing castle task 2 |

The flag remains at Y48. The hook at the shaft records rising Y166,
and `FlagpoleRoutine` advances to engine 5 that same update. The two
stomp signatures above match `HandleStompedShellE` in the verified
source. The after-frame RAM and later same-frame hook capture the
bounce, and the foot and shaft hooks capture background contact.
`PlayerEndLevel` advances the ending on cleared bit 0, which here
comes from the flag base. [Stomp source](../../external/smb1-disassembly/src/prg.asm#L10683)
[Ending source](../../external/smb1-disassembly/src/prg.asm#L4654)

Every grounded 1-1 sample before the flag is above Y192. This contact
uses a final stomp inside the flag base, whereas E060 uses its Koopa
to reach a lower floor upstream and then jumps from that floor.
The flamexx ending saves 124 updates between grab and
task 2 relative to R000. Its actual Koopa transport spans 3,502
updates from revival to restomp, already longer than R000's entire
1-1 interval of 2,290 updates. A transferable ending would need a
different way to put a low actor near the last staircase.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E322-one-one-flamexx-full-flag/compare.py \
  | diff -u experiments/E322-one-one-flamexx-full-flag/evidence.json -
```
