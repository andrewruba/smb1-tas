# E220 · Combine the first 4-2 brick corrections with the changed shelf phases

R000 reaches the displayed axe on 17,868. E122 enters the World 8 pipe
on 7711, one update after the conditional earlier arrival boundary. A
candidate from the stacked X800 bricks first needs X911.625 and 132
integer camera pixels on 6982. The score is the actual correct source
entry, playable 8-1 and calibrated displayed finish.

## Starting state and hypothesis

E218 spans the 64 capped-shelf acceleration remainders with two fixed
recoveries. Its strongest 6938 hold at camera 681 is still 3/8 pixel
short. E147 compares grounded movements after the 6934 support. E187
jointly varies a few updates around two other measured upper-side
starts. Neither couples all the new E218 contact phases with input
choices throughout the fall and held floor.

The E218 movie histories reach Y63 on 6921 with fall speed 3, force 120
and Y fraction 88, with the camera at 681 or 682. The normal vertical
samples are Y66 and 70 on the next two updates, then Y74 through Y110
and lower-strip support on 6934. The upper X800–831 row occupies
Y80–95. On 6922–6923, the left probe can still give an eastward
one-pixel correction if raw speed permits it. This resets the side timer
to 16. Building speed earlier can forfeit that reset. A different
remainder or direction can also change the speed during the fall. On
the lower Y112 strip a fresh A could carry a different acceleration
into the last held update. Its airborne cap or later landing may
cost time at the bridge.

## Exact bounded comparison

Read the byte-checked E218 archive poses after 6921. Compare all
effective horizontal directions with and without B through the air.
Resolve the two upper-side probes in their real order after horizontal
movement on 6922 and 6923. Later dry movement has no upper-side sample.
Verify the floor contact from the lower-strip columns on 6934. On the
floor compare the E214 grounded direction and B classes with the usual
input filtering. Also allow one fresh A plus the normal airborne
directions and B while the timer is positive. With at most four
upward updates from Y112, this hop is below the upper row and cannot
land again within the hold. If another contact or terrain enters the
modeled window, end the screen as incomplete.

Check the complete horizontal tuple, position, side timer and grounded
state against the archived native histories and the two original-start
FCEUX witnesses through their last held updates. Match distinct
complete model states, allowing dominance only by rightmost X at
identical motion after the two upper-side checks. Allow up to 120,000
states per layer and 12 million transitions. Score both the last
held camera separation and the optimistic bridge projection. A branch
with 132 hold pixels earns real replay through 6982. A bridge pass
earns a separately defined carry to the correct source pipe.

```sh
python3 experiments/E220-four-two-upper-side-timer/side.py check
python3 experiments/E220-four-two-upper-side-timer/side.py screen
```

Unselected movies and full observations stay under
ignored `local/experiments/E220/`.

## Results

The movement model matches 2,037 native updates across all 129
archived histories, and 34 updates in the two pinned E218 replays.
The 128 distinct starts give 222,448 modeled transitions and
61,234 last-held states. The grounded and fresh-hop maxima
both reach X812.6875 at camera 681, 5/16 pixel short of the
next integer separation.

The [refined hold](candidates/refined-first-strip-hold.fm2)
omits horizontal input on 6922–6923 so both upper-side responses
refresh the timer. It reaches X807.3125 at raw speed 18 on the
lower strip, then advances to X812.6875 at raw speed 24 on 6938.
Pinned FCEUX reproduces all 17 changed updates from power-on.
The final hold is 1/16 pixel farther right than E218's at the
same camera and speed. It reaches X914.3125 at raw speed 40
on 6982 with separation 131. The measured bridge retains
enough forward position, and the camera misses by one integer
pixel. No source timing continuation qualifies.

```sh
python3 experiments/E220-four-two-upper-side-timer/side.py export
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E220-four-two-upper-side-timer/candidates/refined-first-strip-hold.fm2 \
  --out local/experiments/E220/fceux-refined-hold-002 --start 6921 --end 6982
python3 experiments/E220-four-two-upper-side-timer/catalog.py \
  | diff -u experiments/E220-four-two-upper-side-timer/evidence.json -
```
