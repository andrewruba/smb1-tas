# E249 · Bound the whole 1-1 opening acceleration through running cap

R000 starts playable 1-1 on 196, reaches raw speed 40 at
X78.0625 on 228, and keeps cap through the first bonus-pipe
approach. E104 verified an airborne Down on 563 at X915.5625.
The mouth needs X916. A gain of 7/16 pixel could permit bonus
control on 654, then an earlier surface return and an earlier
flag ending. The actual success criterion is a verified earlier
playable 1-2 and calibrated displayed axe from power-on.

E104 used a width-limited controller search that saw a transient
1/8-pixel lead. E146 checked all modeled jump schedules in a
different flat entrance and tied the same relative running-cap
distance. Its horizontal and vertical recurrence can test the
original 1-1 state directly. E108's relaxation allows independent
air and ground selection and therefore cannot decide this real
landing problem by itself.

## Exact movement comparison

Replay the original R000 from power-on in pinned FCEUX and keep
full RAM on 196–240. At 196 Mario is on continuous Y176 ground,
X40, with zero horizontal speed and force, facing right. Check
the block columns with the verified starting floor and the
absence of any overlapping actor. The PRG0 level 1-1 enemy
stream's first ordinary enemy record is beyond this corridor.
Before the running checkpoint even granting full horizontal speed
from the start gives X120. The local background collision can
only land the player on the floor. The first 32 updates would
need at least 20 to get left of X16 even at +2 raw acceleration
per update, leaving too little time to return to the target.
This places the left screen clamp outside the useful paths.

Reuse E146's horizontal movement classes and dry vertical
recurrence with continuous floor support. Validate the horizontal,
vertical and landing states against every pinned update 197–228.
Independently choose A and every effective grounded or airborne
Left/Right/B mask, including simultaneous directions and the
grounded Down filter. Keep the greatest X for the same movement,
vertical and prior-A state at the same frame. Prune only when
the most favorable horizontal acceleration, accounting for
unavoidable low-cache airtime, cannot tie R000 on 228. The
ceiling is 40 million moves and one million states per layer.
The first bonus-pipe target is X78.5 at running speed on 228.

Replay up to eight different model leaders in the bounded native
game. A lead earns a real bonus-pipe continuation. Without a
lead, replay a changed equal-position history as a diagnostic and
verify it independently in pinned FCEUX. Preserve the original
commands and controller 2 throughout. Store raw output in
`local/experiments/E249/`.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie movies/reference/happylee-smb-warps-1715M.fm2 \
  --out local/experiments/E249/fceux-control-001 --start 196 --end 240
python3 -B experiments/E249-one-one-opening-acceleration-bound/opening_bound.py check
python3 -B experiments/E249-one-one-opening-acceleration-bound/opening_bound.py model
python3 -B experiments/E249-one-one-opening-acceleration-bound/opening_bound.py replay
```
