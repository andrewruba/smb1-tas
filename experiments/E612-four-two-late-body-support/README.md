# E612 · Preserve the deep source foot after the 4-2 runoff

R000 is the displayed-axe timing reference. E609
gets 2.5 pixels ahead of E606 and reaches the source
side on 7156 at Y138. Its next contact loses another
pixel while it is still falling. The stock foot check
runs before the side check and accepts the first five
vertical subrows of a solid metatile. E609's unlanded
7158 pose has Y147. A short earlier left brake could
delay the first overlap until that lower row, while
keeping more eastward position and enough cached speed
for a fresh jump from Y144.

E584 reaches a body foot from a different much earlier
tall-pipe takeoff. E607 and E611 vary the rehop from an
actual 7145 support. This comparison uses E609's late
gap-117 runoff and first creates a new supported state
from that actual approach. Separately test whether a
leftward response to E609's existing 7156 side stop can
avoid the second ejection. Score both at the 7160 gate.

## Bounds

1. Authenticate original-start E609 and the reference
   E606 route, the stock movement and foot/side order,
   and the loaded source tiles. Record E609's exact
   uncaught fall, first correction and cached speed,
   and its repeated side stop. From the physical 7156
   stop, check the ordinary eight horizontal/B masks
   on 7157 and 7158, with Right+B afterward through
   7160. Allow 64 controller movies and 7,750 native
   advances. Measure any avoided refresh, actual X,
   camera, and remaining control at the deadline.
2. From the actual 7147 early capped runoff, compare a
   single contiguous Left+B brake starting on 7148–7153
   and ending on 7153–7156, then use Right+B. For each,
   independently use B alone on 7157 or the inherited
   Right+B. Allow 48 movies and 8,450 native advances
   through 7160. Compare the actual shallow and lower
   feet, first reset, camera and raw/cache speed. A
   real Y144 foot at camera X1216 or earlier may be
   followed by a fresh A on the next update with
   Right+B, Left+B, Left+Right+B, or A alone, using the
   inherited Right+B afterward. Choose at most two
   distinct useful contacts, and allow eight movies
   and 7,350 advances in this continuation.
3. Check actual mouth support and 47/0 by 7160 and
   compare the physical distance to X1348 against
   the remaining updates, granting cap speed and
   one favorable side correction per update as a
   generous screen for these source-side states.
   Retain one independently improved preparation in
   original-start FCEUX. If a real safe mouth appears,
   replay effective Down through the intended room.
   Check World 8 by 7710, playable 8-1 by 7912 and
   calibrated displayed axe before scoring the rule.

Preserve both controller ports, commands and both
simultaneous direction pairs. Keep full emulator
traces under ignored `local/experiments/E612/`.
