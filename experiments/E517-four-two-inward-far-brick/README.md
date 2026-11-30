# E517 · Approach the last 4-2 brick while moving left

R000 is the full-run benchmark. E514 reaches the tall-pipe
roof at X1238.0625/Y64, raw 40 on 7092. Its A8 continuation
clears the tall plant and reaches X1310.5625 at raw 40 on
7121, with only 112 camera pixels of separation. E136 and
E490 tested later braking or a return around the east edge.
Test an inward deep-foot correction from above the strip,
without first crossing its east edge.

## Starting state and bounds

Use the [pinned E514 A8 movie](../E514-four-two-early-tall-pipe-rehop/candidates/early-tall-from-shallow.fm2)
through 7092, its original-start replay and the read-only
PRG0 disassembly. Check the solid X1280 and X1296 tiles at
Y144, the open row below, and the X1256 plant phase. The
small player's Y+32 foot can hit this strip from Y112–127.
`DoFootCheck` sends a descending contact at depth five or
greater to `ImpedePlayerMove`, using the moving direction.
If Mario is moving left, the contact can push one pixel east
and hold the camera. At this strip, the following left side
probe can hit only while Y+24 is at Y144–159. Count real
repeated corrections and measure later running recovery.

1. From the exact 7092 support, use Left+B or Left+Right+B
   on 7093, then fresh A on 7094 or 7095. Compare A1–A4
   with Right+B underneath. The first choice can set facing
   left before the jump and double the later air friction.
   The opposing-direction choice can cause a walking-cap
   launch with a lower arc. At each such takeoff, compare
   continuous Right+B with sustained Left+B beginning on
   7102–7113. Continue through 7138. Allow up to 208 changed
   movies. Verify plant clearance, real far-brick support,
   eastward resets, and the held position separately from
   an approach that keeps speed or only changes height.
2. From up to four distinct early eastward resets in the
   strip, compare B-only and Left+B for zero through six
   updates before resuming Right+B. Use the actual movie
   prefix through the measured correction. Evaluate the
   exact camera and separation through 7160. Allow up to 56
   added movies and at most 31,500 native advances across
   both stages. Pin a useful distinct contact from original
   start in FCEUX if observed. Otherwise report the bounded
   first-pass result and closest measured contact.
3. A live source throat at X1348 or farther, Y128, camera
   X1216 or earlier and destination 47/0 by 7160 earns
   effective Down and a complete descent check, then World
   8 by 7710, playable 8-1 by 7912 and calibrated axe. The
   earlier contact itself is a local result. Keep FM2
   commands, simultaneous directions, and controller 2
   unchanged. Bulk output stays under ignored
   `local/experiments/E517/`.

### Follow the shallow landing toward the eastern probe

The first pass makes leftward arrivals, but they hit the solid
brick at shallow depth and snap to Y112. If the horizontal foot
column is solid before a falling player enters the band, a
four-pixel vertical step cannot produce depth five. The contact
must enter a solid column later or come through a side probe.

From the actual 7092 support, set Left+B on 7093, delay A to
7095–7097, and hold it for 5, 6, 8, 12, 18 or 24 updates.
Retain Right+B until a sustained Left+B on 7108–7112, keeping
the original A bit when the timing overlaps. Allow 90 histories
through 7138. Check whether a later runnable arc can approach
integer X1309 while moving left and still in the brick's probe
band. Allow at most 31,500 total native advances before any
real-reset continuation. Separately bound the earliest X1309
arrival with nonpositive raw speed, granting raw 40 on the
earlier line and a two-unit change of speed per update after
the initial supported launch. For a single last-brick hold,
grant as many as five consecutive eastward pixel corrections at
vertical speed four plus fifteen full held acceleration updates
at the maximum doubled friction. Record the optimistic integer
gap after those updates. Treat a distinct later reset separately.

## Results

The first 208 schedules produce 810 real Y112 brick-top
observations and 543 leftward samples in the probe band. They
produce no eastward reset. The [pinned inward movie](candidates/inward-shallow-brick.fm2)
uses Left+B on 7093, A1 on 7094 and braking from 7102. It lands
at **X1287.375/Y112 on 7126**, moving left at raw -2, with
camera X1175 and gap 112. The FCEUX instruction trace shows the
incoming Y113 foot at depth one. `LandPlyr` snaps to the top
without entering `ImpedePlayerMove`. Original-start FCEUX
matches all 47 sampled native states.

Of 90 later-arc histories, 30 clear the tall plant. None produces
a left-moving sample in the last-brick height band. The generous
position allowance can reach nonpositive raw speed at integer
X1309 on 7131 at the earliest. On 7130 it gives only X1306.8125.
For the single contact-chain alternative, five hypothetical east
kicks plus the maximum 15 held acceleration updates yield at
most 19 integer camera pixels, taking gap 112 to **131**. This
allowance assumes the observed four-pixel falling phase and
grants perfect fractional force. An additional hold at another
obstacle would be a separate case.

The two batches use 28,076 native advances. The highest actual
gap at the strip is 112. None earns a reset continuation or
verifies an earlier intended source latch.

```sh
experiment=experiments/E517-four-two-inward-far-brick
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/inward-shallow-brick.fm2" \
  --out local/experiments/E517/fceux-inward-shallow --start 7092 --end 7138
set -o pipefail
python3 -B "$experiment/brick.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
