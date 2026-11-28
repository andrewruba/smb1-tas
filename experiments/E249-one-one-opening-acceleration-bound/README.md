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

## Verified result

The exact movement model matches all 32 pinned R000 updates and
completes 31,381 transitions. All eight surviving motion states
tie X78.0625 and raw speed 40 on 228. The count and furthest
relative position agree with the E146 flat-entrance calculation.
The change in level geometry does not create a lead before the
1-1 speed cap.

The [changed opening](candidates/equal-opening.fm2) reaches the
same X and velocity on 228 at Y146, two pixels above R000.
Its 45 native samples match every RAM byte in pinned FCEUX
from power-on. The first diagnostic request was rejected before
playback because it lacked the harness's required milestone.
The accepted replay uses the running checkpoint on 228.

The ordinary startup can supply zero of the 7/16 pixel needed
for E104's earlier Down position. The bound covers the flat
movement from playable frame 196. No modeled opening qualified
for a changed bonus-pipe or section timing test.

[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E249-one-one-opening-acceleration-bound/candidates/equal-opening.fm2 \
  --out local/experiments/E249/fceux-leading-001 --start 196 --end 240
python3 -B experiments/E249-one-one-opening-acceleration-bound/opening_bound.py report \
  | diff -u experiments/E249-one-one-opening-acceleration-bound/evidence.json -
```
