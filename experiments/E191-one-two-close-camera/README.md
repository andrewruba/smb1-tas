# E191 · Start the 1-2 return from a camera-close middle pipe

## Starting state and hypothesis

R000 enters the World 4 pipe on 3766 and reaches playable 4-1 on 3981.
The measured earlier entry gate is 3758. E188 loads the correct warp on
3709 but carries about 130 pixels of separation from the camera. Its
closest real Down is still 22.9375 pixels east of the pipe mouth at 3758.

The middle pipe ends at X2943 and Mario's left foot samples integer X+3.
He can still stand on this pipe through X2940.9375. The Warp Zone mapping
loads when the camera reaches X2816. At integer separation 124 or less
the mapping can load while Mario remains supported, avoiding the long
airborne turnaround. E098 verified that contact from its own route. Its
best separation-124 roof arrival was at X2824.0625 on 3669, and its
grounded reversal began on 3723. It missed the earlier entry.

E184 reaches a different grounded Y64 state after 3585 at X2686.25,
camera X2563, raw speed1, and force204. The moving direction is right and
Mario faces left. The scrolling delay expires on 3600. Holding back before
camera motion begins reduces separation. This earlier branch and the
already-mismatching facing may let Mario recover running speed sooner.
Test a grounded camera setup from that state, then replay the actual
middle-pipe approach and return if a competitive roof state survives.

## Bounded arithmetic and playback

Validate E017's existing grounded movement calculation against the 23
read-only E184 FCEUX observations from 3586 to 3608. The arithmetic ranks
input movies. Side support and camera motion are measured in the native
NES game. Before camera motion, on 3586–3599, enumerate every Right+B or
neutral sequence, and sequences with one separate Left+Right pulse of
one update or two consecutive updates. The finite family contains
184,320 schedules. Discard predicted backward travel and any 3599 state
outside integer separation 123–129.

Rank each distinct remaining movement state after 3599 under three
recovery profiles through 3684: uninterrupted Right+B, one Left+Right
then Right+B while raw speed is 11–22, and two Left+Right then Right+B
while raw speed is 14–22. Repeat the selected pattern while its speed
window permits a new pulse. Rank by first running arrival at X2824 and
retain the eight fastest states per predicted separation and profile.
Replay at most 168 selected changed histories, plus a continuous running
control and the automatic parent and restore, through 3684. The ceiling
is 20,514 native updates. Compare actual camera separation, roof support,
speed, collision timer and time to the usable takeoff band.

For a competitive roof state, separately define a finite landing and
grounded reverse screen. Measure the actual World 4 pipe input and
playable 4-1 against 3981. Verify selected findings with original-start
pinned FCEUX. The path `local/experiments/E184/phase-wall-fceux-001/trace.csv`
comes from the pinned E184 `shifted-wall-approach.fm2` replay through
4010. Generated files for this experiment are under ignored
`local/experiments/E191/`.

```sh
python3 experiments/E191-one-two-close-camera/approach.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2 \
  --config local/experiments/E191/approach.json \
  --out local/experiments/E191/approach-001
```

## Results

Gameplay pending.
