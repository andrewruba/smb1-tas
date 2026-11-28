# E192 · Build camera separation on the ledge between the 4-2 pipes

R000 finishes in 17,868 displayed frames. E122 enters the 47/0 source
pipe on 7161 and the World 8 pipe on 7711. A candidate needs actual
source entry by 7160, destination 47/0 maintained throughout descent,
and playable 8-1 and full displayed timing from power-on. On the
observed normal path, the camera must stay at or west of 1216. A
screening result is the position and camera before the source mouth.

## Hypothesis

E183 and E187 approach the camera problem at X800. E136 crosses the
first near pipe on 7069 and retains approximately 21 frames of lead
at the far brick strip, with 112 integer camera pixels. E086 seeks a
hold at the taller X1248 pipe. E148 seeks a hold after that taller
pipe. There is a separate ledge at X1216–1247 and Y144 between the
two pipe tops. The running near-pipe support can reach that ledge
early enough to test a camera hold there.

The small-player right foot samples the ledge at integer X1204 or
farther east. The right side samples it from X1203 when player Y is
120 or lower on screen. A short jump can clear the side while rising.
During descent, the foot check normally snaps to Y112 if its returned
low nibble is below five. A deeper contact at Y117–127 instead calls
`ImpedePlayerMove`. A leftward input can change the direction of
that one-pixel correction and refresh the side timer. Entering below
the ledge could still leave Mario too low to clear the tall pipe. A
successful offset needs measured height, X and pace after the pipe
as well as a suitable camera.

## Bounded controller comparison

Use the exact E136 near-pipe starts after frame 7069. The left-facing
start is X1180.5/Y128 at raw 40. The right-facing start is X1180.5625
with the same height and speed. Both have camera 1068. Reconstruct
their original-start inputs from E136's tracked near-pipe generator
and verify the saved archive hashes. Jump on 7070. Hold A for one
through five updates. Independently start a Left+B interval on
7070–7076 for six through fourteen updates, followed by zero or two
B-only updates. Use Right+B otherwise and preserve the specified A
sequence, original commands and controller 2. Each start has at most
630 changed histories plus one restoration comparison through 7100.

Observe actual first support at Y112, descending low foot contacts
at X1204–1224/Y117–127, camera and relevant motion. For up to four
distinct useful low contacts, test Left+B or Left+Right+B on the next
one or two updates, use B through relative update 5, 7 or 9, and use
Right+B after the chosen restart. Compare continuous recovery or one
fresh Right+B+A on 7098, 7101, 7104, 7107 or 7110, held for 12 or 24
updates. End the 132-input recovery groups on 7152. Check whether the
low contact can take a tall-pipe support or survive its crossing with
enough camera separation and forward position. The ordinary target
on 7152 is X1336.625 with at least 132 integer camera pixels and
destination 47/0. A promising different state at the source merits
its own early Down and destination test before timing claims.

Replay selected movements from power-on in pinned FCEUX and compare
the overlapping native observations. Store bulk output under
ignored `local/experiments/E192/`.

```sh
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py check
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py scout --seed left
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py scout --seed right
python3 experiments/E192-four-two-pipe-ledge-offset/ledge.py recover
```

## Verified short-jump results

Both batches complete 630 changed histories and one restoration check,
for 53,322 emulated updates total. All 1,260 changed movies snap to the
ordinary Y112 ledge support on 7086, 7088, 7089, 7091 or 7092. An
independent scan of the raw snapshots finds no descending Y117–127
pose at integer X1204–1224, even with no speed or side-timer requirement.
The best camera separation on 7100 is 112 integer pixels. No movie
qualifies for the defined low-contact recovery or the source-pipe test.

The [westernmost ledge support](candidates/west-ledge-support.fm2)
moves from X1205.8125/Y109 on 7085 to X1206.875/Y112 on 7086, with
camera 1094 and speed 17 at support. The [fast witness](candidates/tall-pipe-side.fm2)
reaches X1220.8125/Y112 at speed 40 on 7086. It meets the separate
tall-pipe side on 7092, which sets the side timer to 16 and leaves Mario
at X1234.8125 with camera 1123 and zero horizontal speed. Camera
separation at that contact is 111 integer pixels.

Pinned FCEUX 2.8.0 reproduces all 24 overlapping full-RAM observations
for each movie from power-on. The bounded comparison establishes the
ordinary ledge snap and the later tall-pipe stop. It measures no earlier
source latch or playable split. The [compact evidence](evidence.json)
records both configuration results and selected replay hashes.

```sh
for witness in west-ledge-support tall-pipe-side; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E192-four-two-pipe-ledge-offset/candidates/$witness.fm2" \
    --out "local/experiments/E192/fceux-$witness-001" --start 7077 --end 7100
done
python3 experiments/E192-four-two-pipe-ledge-offset/catalog.py \
  | diff -u experiments/E192-four-two-pipe-ledge-offset/evidence.json -
```

## Earlier horizontal braking before the first-pipe landing

The westernmost short jump is still 2.9375 pixels east of the last
sixteenth-pixel position before integer X1204 on 7086. The unchanged
E136 walk-off already reaches Y143 or 144 at X1203 on 7078, below the
ledge's descending-contact band. Try changing the first-pipe landing
position instead, so the second jump can descend deeper before its
right foot reaches the ledge. This requires a real first-pipe landing
and a live second jump.

Use the same two exact E136 movies, through the last original A on
7055. Insert Left+B or Left+Right+B on 7056–7061 for five through nine
updates. Use uninterrupted Right+B outside that interval, with a
fresh A on 7070 held for one or two updates. All braking thus ends on
7069 or earlier. Preserve movie commands and controller 2. The two
batches each define 120 changed histories through 7100 and one
restoration comparison, at most 12,545 emulated updates per seed.

Require Y128 ground at integer X1152–1180 on 7069, then measure any
descending Y117–127 at integer X1204–1224. A low pose qualifies for
the original recovery comparisons if it has zero horizontal speed
and side timer 16, showing a correction before normal ledge support.
Test up to four distinct eligible states in the previously specified
recovery groups, with at most 132 changed inputs each through 7152.
Replay selected witnesses from power-on in pinned FCEUX. A qualifying
source approach still needs a separately defined latch test.

```sh
python3 experiments/E192-four-two-pipe-ledge-offset/west.py check
python3 experiments/E192-four-two-pipe-ledge-offset/west.py scout --seed left
python3 experiments/E192-four-two-pipe-ledge-offset/west.py scout --seed right
python3 experiments/E192-four-two-pipe-ledge-offset/west.py recover
```

### Verified western first-pipe result

The two batches complete 240 changed histories and two restoration
checks. Of these, 220 keep first-pipe support on 7069. Neither batch
finds a descending Y117–127 pose at integer X1204–1224, so the
conditional recovery groups stay unused.

The [westernmost first-pipe landing](candidates/western-first-pipe.fm2)
reaches X1174.5/Y128 at raw speed 24 on 7069, six pixels west of its
original first-pipe landing. Its short jump reaches X1203/Y111 on 7088,
then X1204.5/Y112 with ordinary ledge support on 7089. It holds 112
integer pixels of separation through 7100. Pinned FCEUX 2.8.0 matches
all 32 overlapping full-RAM snapshots from power-on. See the
[compact follow-up evidence](west-evidence.json).

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E192-four-two-pipe-ledge-offset/candidates/western-first-pipe.fm2 \
  --out local/experiments/E192/fceux-western-first-pipe-001 --start 7069 --end 7100
python3 experiments/E192-four-two-pipe-ledge-offset/west_catalog.py \
  | diff -u experiments/E192-four-two-pipe-ledge-offset/west-evidence.json -
```

## Delay the first ledge foot sample by one update

The westernmost witness reaches the right-foot threshold at X1204.5
on 7089. Moving 9/16 pixel less that update would keep integer X below
1204. Applied to the recorded 7088 state, `ImposeGravity` without a
ledge snap projects Y114 on 7089 and Y117 on 7090. The right-side
probe first sees the ledge at Y120. Reaching integer X1204 on 7090
would therefore put the foot check at depth 5 before that side probe.
The code can move a rightward player one pixel west and set timer 16
on such a foot contact. That response and any usable camera change
require playback.

Use the pinned westernmost first-pipe movie through 7079 at
X1189.5, raw speed 24, and fractional force 92, facing left while
moving right. Keep the first pipe landing, jump edge, and A release.
Apply Left+B from 7080–7087 for one or two updates. Coast with B alone
for zero, two, four or seven updates, then resume Right+B. This
defines 64 changed histories and one restoration comparison through
7100, up to 8,465 emulated updates. The airborne motion arithmetic
puts 29 of those histories west of integer X1204 on 7089 and at or
east of X1204 on 7090 before any collision.

Observe Y117–119 contacts at integer X1203–1208 after a possible
one-pixel west correction, with zero speed and timer 16. Track Y120–127
contacts separately because the side probe can also occur there. Pin
a representative newly observed foot contact from power-on, then
check camera, position and support on 7100. Any later recovery or source
latch needs a separate definition.

```sh
python3 experiments/E192-four-two-pipe-ledge-offset/edge.py --check
python3 experiments/E192-four-two-pipe-ledge-offset/edge.py
```

### Verified delayed-foot result

All 64 changed histories and the restoration comparison complete.
Twenty-nine record the predicted Y117 foot correction on 7090. The
next correction on 7091 resets the side timer to 16 at Y121 in all
29. Fifteen finish that update at integer X1203 and the other 14 at
integer X1202, just west of the configured later-contact diagnostic.

The [selected movie](candidates/delayed-ledge-foot.fm2) stays at
X1203/Y114 on 7089, then reaches X1203.5/Y117 with zero speed and timer
16 on 7090 after the west correction. The later correction pushes it
back to X1202.5 on 7091. Camera 1092 stays held through 7100, where
the movie has the best forward position of the deep-contact routes at
X1206/Y158, raw speed 13 and 114 integer pixels of separation. Pinned
FCEUX 2.8.0 matches all 22 overlapping full-RAM snapshots from power-on.

The eastmost first contact is X1204.375 at zero speed on 7090. An
optimistic continuation can gain two raw speed units per update up to
40, or gain a pixel east and reset speed to zero. Even with those
choices and no terrain constraints, it reaches at most X1335.625 on
7152, one pixel short of the ordinary approach target. From the best
measured 7100 contact route, even instant running speed would reach
only X1336. The deep contact holds the camera as Mario falls below the
ledge, leaving too little pace for this source approach. No route
qualifies for a latch or playable split test. See the [contact evidence](edge-evidence.json).

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E192-four-two-pipe-ledge-offset/candidates/delayed-ledge-foot.fm2 \
  --out local/experiments/E192/fceux-delayed-ledge-foot-001 --start 7079 --end 7100
python3 experiments/E192-four-two-pipe-ledge-offset/edge_catalog.py \
  | diff -u experiments/E192-four-two-pipe-ledge-offset/edge-evidence.json -
```
