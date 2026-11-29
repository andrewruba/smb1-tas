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
