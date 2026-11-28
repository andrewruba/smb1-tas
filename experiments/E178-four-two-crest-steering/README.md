# E178 · Steer across the running jump's crest at the second 4-2 strip

R000 finishes in 17,868 displayed frames. E122 enters the correct source
pipe on 7161 and the World 8 pipe on 7711. Score a correct 47/0 source
entry by 7160, then actual World 8 pipe entry, playable 8-1, and the full
displayed finish. Source entry is conditional on bridging the earlier
X864 brick contact into enough camera separation and forward position.

## Hypothesis

E130's fast low route holds the camera at 745 and reaches X876.75 on 6963,
a quarter pixel short of separation 132. It reaches X916.8125 at raw speed
40 on 6982. E163 verifies separation 132 with its slower jump and falls
short of the forward position. E166 changed A during the rise and lost
the required camera hold. Preserve the original running-class A sequence
and vary the horizontal displacement and direction across the crest.

On the running jump, the right side probe at X+13 and Y+24 can stop Mario
at the west face. Below Y120 that side sample clears the solid row. The
right foot can still reach X864 from integer X852. `DoFootCheck` ignores a
solid foot while rising. On a deep, nonnegative foot sample it passes the
current moving direction to `ImpedePlayerMove`. The resulting correction
can go east or west. After the feet drop below that row, the left side
probe needs integer X862 to keep correcting east. An earlier or deeper
contact could reach that probe at the right phase while holding a more
western camera. The stock interaction and useful offset require playback.

## Bounded controller comparison

Use exact power-on FM2 prefixes from E130 and E151 with their recorded
camera and movement. The first three roots are reconstructed from the
tracked E130 edge configuration and checked against the exported movie
hashes. The fourth is the tracked E151 rising pass. Independently choose
B, Left+B, Right+B or Left+Right+B on four consecutive updates, retaining
the source A bit and all commands and port 2 input. Use inherited input
outside the updated window. Each root contributes up to 255 changed
histories through 6943 and one restored comparison. The combined
scout ceiling is 34,940 native advances.

| Root | Source launch and hold | Editable updates |
| --- | --- | --- |
| `early` | E130 6923, A11 and left facing | 6936–6939 |
| `west` | E130 6924, A11 and left facing | 6937–6940 |
| `high` | E130 6924, A12 and left facing | 6937–6940 |
| `deep` | E151 rising pass | 6938–6941 |

Read each first descending foot response at Y117–127 and X852–863. Watch
X, camera, moving direction, side timer and vertical speed. Keep at most
six distinct changed contact states. Rank one per root by deepest
camera-relative X with priority to an eastward correction, then the two
earliest remaining distinct states. A state may qualify with the same
X as the source when its vertical phase, moving direction or contact
frame has changed. From that exact movie prefix, independently choose the
same four horizontal inputs on the next three updates. Then coast with
B until a running restart on the sixth, eighth or tenth update after
contact. Compare continuous Right+B against the four-update E130
Left+Right+B pulse starting on 6960. Each group has at most 384 changed
histories and one restoration check through 6982. The combined
recovery ceiling is 150,462 native advances.

Record the last held-camera update and live X on 6982. Require jointly
132 integer pixels of separation and X911.625 at that checkpoint before
spending trials on the gap and pipe. Retain and independently replay
representative new contacts in pinned FCEUX. This comparison uses only
controller input and read-only emulator observations. Bulk output stays
under ignored `local/experiments/E178/`.

```sh
python3 experiments/E178-four-two-crest-steering/scout.py check
python3 experiments/E178-four-two-crest-steering/scout.py scout
python3 experiments/E178-four-two-crest-steering/scout.py recover
```

## Results

The four scouts complete 1,020 changed histories with four restoration
checks. They produce 333 distinct changed contact states in the defined
window. Every one retains the same Y118 foot-contact phase and rightward
moving direction. The best western state reaches X856.9375 at camera 745
on 6940, matching E130's position with a different force. The early root
contacts one update earlier at X853.9375 and camera 742, matching its
previous route position. The high A12 family produces no eligible
descending-contact state. Five states qualify for recovery.

All 1,920 changed recovery histories complete. The [strongest camera
hold](candidates/best-camera-hold.fm2) reaches X876.625 and camera 745 on
6963, with timer 1 and raw speed 24. That is 3/8 pixel short of integer
separation 132 and 1/8 pixel behind the strongest E130 hold.

Eighty-eight recoveries clear the X911.625 position cutoff on 6982. The
[best separation of those](candidates/close-running-recovery.fm2) is
131 integer pixels at X912.9375 and camera 781, with raw speed 39. Its
last held sample is X876.375 and camera 745 on 6963. On 6964 the timer
expires and the camera advances to 746 as Mario reaches X877.8125.
The near-integer relative X on 6982 thus occurs after scrolling has
resumed. The fastest recovery reaches X917.8125 at raw 40 on 6982,
with 129 integer pixels of separation. No recovery meets both cutoffs.

Pinned FCEUX 2.8.0 confirms both selected movies from power-on through
6982 with 94 matching game RAM snapshots. No source-pipe comparison
qualified and no section or full-run timing was measured. An upstream
contact that changes the western stop's depth or vertical phase remains
a separate setup. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E178-four-two-crest-steering/candidates/close-running-recovery.fm2 \
  --out local/experiments/E178/fceux-close-001 --start 6936 --end 6982
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E178-four-two-crest-steering/candidates/best-camera-hold.fm2 \
  --out local/experiments/E178/fceux-hold-001 --start 6936 --end 6982
python3 experiments/E178-four-two-crest-steering/catalog.py
```
