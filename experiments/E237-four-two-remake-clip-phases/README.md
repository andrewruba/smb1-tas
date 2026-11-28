# E237 · Carry new acceleration phases into the public 4-2 clip

DJ Incendration's public remake reaches the correct 4-2 source
pipe on 7161, the World 8 pipe on 7711 and playable 8-1 on 7933.
The pinned displayed finish ties R000 at 17,868. A correct source
entry by 7160 could reach the conditional 7710 World 8 pipe and
7912 playable boundary. The first test is whether the clip can
reach X564.125 with at least 132 integer camera pixels on 6843.

## Exact archived approach

Use E236's [public remake](https://tasvideos.org/UserFiles/Info/75351461061927446),
with its verified idle port 2 adaptation and unchanged author
input. The adapted FM2 SHA-256 is
`5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29`.
It has the following measured states.

| Update | Mario X / Y | Raw speed | Force | Camera |
| --- | --- | ---: | ---: | ---: |
| 6796 | 479.5625 / 128 | 0 | 96 | 361 |
| 6814 | 496 / 112 | 24 | 208 | 364 |
| 6843 | 563.5 / 84 | 40 | 24 | 431 |

E204 observed force 112–140 on its deep Y128 floor. E200's
X496/Y112 support has force 112 and projects X563.25 on 6843.
The remake's actual 6843 arrives 1/4 pixel farther right at
the same required camera separation. It still needs 5/8 pixel.
The different force at an equal support is the exact new setup.

Obtain one pinned original-start remake observation with full RAM
over 6632–6843. Confirm the earlier E236 samples, airborne state,
open side bits, raw and cached cap and 2.5 pixels of displacement
in each candidate coast update. Match the movement arithmetic
against the 29 real remake updates following the 6814 support.
Then run the E200 generous calculation from that support alone
before comparing other exit histories.

## Finite remainder and exit comparison

The archived cap-speed remainder rises by 200 modulo 256 on
6633–6644 and by 228 on 6664–6682, 6687–6705 and 6715–6727.
The first span has the old facing left, which doubles dry
running friction to 456. Omitting Right should add 56 modulo
256 in that span and 28 in the later spans while Mario
continues in the air at cap. Retain A, B and all other
inputs and original commands. Independently confirm the
faces in full RAM before playback of any changed history.

Use the first N later-span omissions for 0–51 units of 28.
For 52–63 units add the smallest number of first-span omissions
and use the appropriate first 50 or 51 later omissions.
There are 63 changed movies plus the direct and restored remake
controls. This samples all 64 possible forces modulo four
under the verified cap-preserving arithmetic. Observe the
individual omitted steps, 6771/6772 preclip approach, 6796
contact, 6814 support and actual 6843 checkpoint using at most
20,347 native updates. Retain only verified coasting histories
with grounded Y128, X at least 479.375, camera at most 362,
speed zero and Left blocked on 6796 for further exit trials.
Keep the unchanged remake and up to eleven distinct
such states ordered by farther X and earlier camera.

Reuse E200 and E204's 160 exit schedules per retained movie.
Test fresh A on 6797 or 6798, one or two held updates, all
four horizontal masks with B before launch and on its first
two updates, and Right+B through 6820. The aggregate maximum
is 128,208 native advances with direct and restored controls
and twelve starts. Observe actual upper Y112 support and
camera. For each distinct plausible support, apply E200's
checked relaxed running model with two million transitions
total and 100,000 states per layer. It allows grounding or
airborne movement independently of actual support and checks
necessary forward position and held-camera budget. Any model
limit marks the comparison incomplete. A qualifying
calculation or an observed faster pose with 132 camera pixels
earns a separately bounded actual pace and source-pipe test.
A distinct leading observed phase also earns a short pinned
original-start witness. No local checkpoint is a verified
section or finish improvement.

```sh
python3 experiments/E237-four-two-remake-clip-phases/remainder.py check
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie local/experiments/E236/remake.fm2 \
    --out local/experiments/E237/fceux-source-001 --start 6632 --end 6843
python3 experiments/E237-four-two-remake-clip-phases/remainder.py support
python3 experiments/E237-four-two-remake-clip-phases/remainder.py phase
python3 experiments/E237-four-two-remake-clip-phases/remainder.py exit
python3 experiments/E237-four-two-remake-clip-phases/remainder.py bound
```

Keep full observations and unselected movies under ignored
`local/experiments/E237/`.

## Pinned control and limited FCEUX fallback

The pinned original-start replay matches all 212 E236
observed updates and confirms the starting states of all
four coast spans. The normal movement calculation matches
all 29 remake updates after 6814. From the exact X496/Y112
support with force 208 it evaluates 26,256 updates and
ties the remake's measured X563.5 on 6843. That remains
5/8 pixel short of the ordinary source-approach target.

The native phase batch is excluded. Its unedited remake
control is still on the title screen on 6632 while the
pinned remake is playing 4-2. The remake's single Start
press is on input row 34, eight rows before R000's.
This shows a playback incompatibility for the downloaded
prefix rather than an in-level comparison. The following
amendment uses the exact original-start adapted remake in
pinned FCEUX.

Use only the twelve phase schedules adding 16 through
60 modulo 256 to the saved 6771 force 192, in
steps of four. Their target forces are 208–252.
On 6772 the saved grounded Left step subtracts 208
from the force. At these phases it can keep raw speed
40 through the first brake. Each changed movie omits
only the authorized Right input rows selected by the
existing force calculation. Verify the remaining bytes
of every row and header before replay. Keep the other
controller and same original power-on start.

For each target, use the existing `verify.py` for a
serial pinned replay through 6843. Compare all RAM on
6632 against the unchanged original-start FCEUX
control. Through 6771 check real cap speed, position,
camera and physical state, and compare the force with
the predicted cumulative change. Record the first
mismatch and exclude it from qualifying continuation.
Measure the actual brake, 6796 deep pose, 6814 upper
support and 6843 X and camera. X564.125 with the required
separation earns a separately defined pace and source
continuation. No alternative exit is part of this fallback.

```sh
python3 experiments/E237-four-two-remake-clip-phases/fallback.py check
for force in 208 212 216 220 224 228 232 236 240 244 248 252; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E237-four-two-remake-clip-phases/fallback.py run "$force"
done
python3 experiments/E237-four-two-remake-clip-phases/fallback.py report
```

### Verified fallback

All twelve FCEUX histories match the complete original 6632
state and retain the predicted physical trajectory and force
through 6771. Each retains raw speed 40 on 6772.
The four extra sixteenths of a pixel through 6775 change what
happens on 6786. The original remake is still west of the
side probe at X466.9375/Y121, raw speed 32. The force-208
history instead crosses X467 and takes a one-pixel west
correction to X466.1875/Y121. Its right collision bit clears
and raw speed becomes zero.

Every changed force reaches the early side stop on 6786.
No changed history reaches the supported Y128 clip on 6796.
The best 6843 position is X466.625 with camera X355, giving
111 integer pixels of separation. The original remake remains
the strongest recorded pace at X563.5 with 132 pixels of
separation. There is no qualifying source-pipe continuation.

[Compact evidence](evidence.json)

```sh
python3 experiments/E237-four-two-remake-clip-phases/catalog.py \
  | diff -u experiments/E237-four-two-remake-clip-phases/evidence.json -
```

## One fixed early steering follow-up

Use the existing force-208 original-start movie through
6772. It reaches X438.0625/Y176 at raw speed 40 with force
zero, facing left and moving right. The next three inputs
are A only. Follow the same A hold and add Left on 6773
and Right on 6775. Leave 6774 and every other row unchanged.
The retained player-two mask and movie commands agree
byte-for-byte with the measured phase parent.

The predicted raw speeds over 6773–6775 are 38, 38 and 40.
The opposing air steering spends exactly four sixteenths of
a pixel while preserving the alternate force at the end of
6775. It returns Mario to the remake's X445.3125 there.
That should put the 6786 probe back at X466.9375, just west
of the observed stop. The actual side probe, deep clip
and resulting exit retain their own measured gates.

Replay exactly one changed movie in pinned FCEUX from
power-on through 6843. Require identical full RAM at 6772.
Observe 6773–6775, the 6786 side, 6789 contact, the deep
6796 pose, 6814 upper support and 6843 camera/position.
If there is a live Y112 support on 6814, use the same
relaxed running calculation with at most 100,000 model
updates. An actual X564.125 with separation 132, or a
distinct measured support whose bound can reach it, earns
a separate real source and 8-1 continuation.

```sh
python3 experiments/E237-four-two-remake-clip-phases/rescue.py check
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E237-four-two-remake-clip-phases/rescue.py run
```

The pinned replay matches the full force-208 state on 6772
and spends the predicted quarter pixel during the three
updates. Mario passes X466.9375/Y121 on 6786 at raw speed
32 with open side bits. He reaches the deep clip on 6796
at X479.5625/Y128 and force 112. The remake's only
different RAM byte at 6786 and 6796 is the horizontal
force. All 2,048 bytes match the remake at the X496/Y112
support on 6814 and again at X563.5/separation 132 on
6843. The relaxed bound likewise ties X563.5. The
changed entry survives the clip and provides no retained
position or phase gain.

[Fixed follow-up evidence](rescue-evidence.json)

```sh
python3 experiments/E237-four-two-remake-clip-phases/rescue.py report \
  | diff -u experiments/E237-four-two-remake-clip-phases/rescue-evidence.json -
```
