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
