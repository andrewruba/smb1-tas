# E443 · Carry fractional position out of the late first 4-2 corner

R000 is the full-run reference. E311 reaches X563.5 at raw speed 40
with 132 integer pixels of camera separation on 6843. The ordinary
earlier source pipe needs another 10/16 pixel at the same gap.

Use E317's pinned [late corner](../E317-four-two-variable-corner-jump/candidates/corner-3-relative.fm2).
The first foot was X473.875 before the correction on 6790, 3/16
pixel east of the comparable E311 contact one update earlier. The
shifted release preserves those 3/16 relative to shifted E311, but
reaches X561.1875 at camera X429 on the actual 6843. A separate
compressed release in E317 reaches the shelf one update sooner
and gives up two integer camera pixels. E318 checks four fixed
jump choices from two special late launch forces. The more recent
E437 and E439 controller grids use the early E311 contact. Check
the actual late movie's matched wall and jump window independently.

`DoFootCheck` can send an invalid landing directly to
`ImpedePlayerMove` with its direction from `Player_MovingDir`.
The correction stops raw speed but retains force and cached speed;
`ScrollHandler` has already run when that occurs. From X477.75 and
Y124 on 6795, the next two updates usually each correct Mario one
pixel east and rearm the camera hold. Ground facing preparation and
airborne `LRAir` handle Right and coasting differently on 6798–6800.
Try to retain the held camera while charging the faster acceleration
sequence before the next shelf.

## Bounded controller comparison

1. Authenticate the original-start E317 trace through 6843. Start
   after 6795 with camera X361, raw speed zero, force 172, left
   facing and motion, and a side timer of 16. The native restored
   control must match all overlapping FCEUX RAM. Compare all eight
   horizontal/B masks on the 6798 fresh A row and on 6799, and
   hold A for either one or two updates. Keep the parent Right+B
   through 6814 and its 6815–6816 inputs to measure the first live,
   open Y112 support. Separately
   compare each one-row change on 6796 or 6797 while preserving the
   rest of E317. Also try delaying the fresh jump to 6799 after
   each of the eight grounded prep masks on 6798, with B+A or
   Right+B+A and a one-update hold. Keep simultaneous directions,
   command bytes and controller 2. Cap this stage at 159 changed
   histories and 11,000 native advances.
2. Continue up to six distinct strongest open shelf states, grouped
   first by whether the held geometry can still reach 132 pixels.
   Prefer stronger projected 6843 X and then earlier support, and
   preserve the best case in the secondary geometry group if present.
   Compare original-time E317, continuous Right+B, and the E311
   shelf-relative Right+B, Left+B, Right+B+A release. For the
   relative release also try omitting the initial grounded run,
   A held twice instead of once, and two neighboring grounded
   steering choices before A. Compare each with the matching
   inherited first shelf and 6843 position. Allow 42 continuations
   and 9,500 native advances. Pin a distinct qualifying fractional
   carry from power-on in FCEUX through 6843.
3. Score support at its observed update and at the same movie
   frame where comparable. Count each sixteenth retained by
   the live 6843 endpoint at raw 40 and gap at least 132. A route
   meeting X564.125 earns a real 47/0 entry on 7160, World 8 entry
   on 7710, playable 8-1 on 7912 and calibrated displayed-axe
   comparison. Keep bulk output in ignored `local/experiments/E443/`.

## Results

The wall batch completed 157 changed controller schedules. The 37
continuations covered six of the 22 distinct observed shelf states.
The two batches used 18,801 native advances and both restored
controls matched the original-start FCEUX RAM throughout their
observation windows.

Right+A on 6798 followed by Right on 6799 gives the strongest
projected early shelf. Mario reaches X494.3125/Y112 at raw 24 on
6814, one update before the pinned late movie. The shelf holds
130 integer camera pixels. The best continuation from this measured
footing reaches X561.625 on 6843, **7/16 pixel** ahead of the pinned
late movie at the same date and two camera pixels short of its
separation. E317's earlier compressed comparator already reaches
X561.8125 with the same 130-pixel separation.

Nineteen changed endpoints keep live raw 40 and 132 camera pixels.
Their strongest X is **561.1875**, a tie with E317 and 37/16 pixels
behind E311. No changed schedule earns a separate original-start
FCEUX replay or an early source-pipe timing check.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E443-four-two-late-corner-subpixels/late.py \
  | diff -u experiments/E443-four-two-late-corner-subpixels/evidence.json -
```
