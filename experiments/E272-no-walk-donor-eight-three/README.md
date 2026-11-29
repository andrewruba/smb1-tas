# E272 · Trace the stock no-castle-walk donor through 8-3

Use the attributed [Destroyer3886 submission](https://tasvideos.org/10643S)
and the exact `control197` FM2 already replayed from power-on in E060.
The adaptation changes the title-screen Start press and inserts one
neutral input before the first normal movement input. E060 verified
the 1-1 shortcut through frame 6000, including a real Y166 grab and
next-update castle task 2. The submission describes a no-walk goal.
Its actual 8-3 route and cost in the pinned emulator remain unmeasured.

## Fixed replay and comparison

Replay the exact archived `local/experiments/E060/control197-001/movie.fm2`
with SHA256 `923d6a5d9725d4c349cd8ecd624aac791e8bfab33c09a9a7810694ad904b38a9`.
Use the pinned read-only FCEUX observer from power-on through 29500,
sample complete RAM starting at 196, and match the shared prefix to
E060. Preserve every controller bit and command of this already
adapted movie. Only one replay is scoped. A cold-start timeout can be
retried with the identical inputs and a new runtime directory.

Locate active 8-3 and comparable playable 8-4 from the actual area
and game states. Extract the last flag attachment, clock, engine,
task 2, right collision bit and first useful footing. If there is an
earlier underfloor entry or enemy-assisted contact, log the first
stomp or side event, X/Y, horizontal and vertical movement, relevant
live enemy identity and the controller sequence. Compare the measured
8-3 elapsed duration to R000's playable 13122 to 15223. A route
from this different category requires a distinct stock warps transfer
and original-start calibration to claim any gain. If the fixed movie
does not reach 8-3, report its last comparable playable section and
the first decisive failure after E060. Keep the full replay under
ignored `local/experiments/E272/`.

## Verified donor route

Pinned FCEUX completes the fixed adapted playback through 29500.
All **5,805** overlapping full-RAM samples agree with E060. Playable
8-3 starts on 24057, and playable 8-4 starts on 26536. That is **2,479
frames**, 378 slower than R000's 2,101-frame 8-3 segment.

The 8-3 route follows a **rightward Bullet Bill**, then stomps it near
the flag. The measured cannon table has X288, X544 and X1376. The last
cannon at X1376/Y176 writes a Bill to slot 1 on 24641, and it accepts
rightward movement at raw +24 on 24642. The object stays in slot 1
at Y168 until the stomp. On 25987 Mario is X3406.8125/Y175 and the
Bill is X3395. Its contact bit sets and its state becomes 32 while
Mario receives vertical speed −3. The bounce grabs at **Y165** on
25993. The next forced step sets right collision bit 0 to zero and
starts task 2 on 25994 with clock 220. The last rise uses cache 22.
No playable Y192 floor occurs in this level.

The 1,346-update flight accounts for the transfer problem. R000 starts
the level on 13122 at X40. In `ProcessCannons` and `BulletBillHandler`
(`prg.asm:5662–5756`), the Bill uses a stationary cannon X and checks
Mario on the east side for rightward travel. Even giving Mario 2.5
pixels per update from the start and allowing the direction with only
40 pixels of clearance, the earliest ordinary rightward shot from
X1376 is 13673. Reaching the donor's stomp X3395 at the verified
1.5-pixel Bill speed then takes until **15019**, 361 updates past the
latest useful E268 no-firework grab, even before the bounce. This is
an optimistic bound on transferring this particular Bill and contact.
No stock warps transfer or new record was attempted.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E060/control197-001/movie.fm2 \
  --out local/experiments/E272/donor-001 --start 196 --end 29500
python3 -B experiments/E272-no-walk-donor-eight-three/survey.py \
  | diff -u experiments/E272-no-walk-donor-eight-three/evidence.json -
```
