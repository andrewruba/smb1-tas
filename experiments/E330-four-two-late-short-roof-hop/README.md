# E330 · Launch a short 4-2 roof hop later

The [E122 World 8 route](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
enters the pipe on 7711 and starts playable 8-1 on 7933. The target is
a correct World 8 latch by 7710 and a playable 8-1 start on 7912.
The [E131 return comparison](../E131-four-two-interleaved-roof-turn/README.md)
puts E122's X937.75/Y128 right-pipe support on 7659 at projected
X813.75 on 7710, 0.8125 pixels east of the mouth.

## Starting state and hypothesis

Take the pinned E122 movie through 7596. Small Mario is grounded at
X882.0625/Y32 with raw and cached speed +40, horizontal force 72,
rightward facing and motion, and running timer 10. The camera is
locked at X770 with warp control 6. The roof's last tile ends at
X959 and clears Mario's left foot when he reaches integer X957.
Preserve both controller ports and all movie commands outside the
first-controller edits.

[E315](../E315-four-two-short-hop-corner/README.md) starts its short
hops on 7597–7606. The covered hop that first clears the falling lip
reaches X957/Y32 on 7626 at raw +40, then hits the east wall. E315's
best separate right-pipe support is X954.375/Y128 at raw −24 on 7655.
[E313](../E313-four-two-postlock-falling-jump/README.md) tests fresh
launches through 7603 and holds of eleven updates or longer.

Try fresh jumps on 7607–7622 with only one to three A updates. For
example, the free vertical arc from a one-update launch on 7607
reaches downward Y33 on 7627 and Y129 on 7651. If the left foot
clears the roof on that descent, Mario can reach pipe height earlier
than E122. Brake before the falling corner to reduce the reversal at
the east wall. A late hop can still reland or be too far east for a
fast return. The free arc supplies steering dates and leaves those
collision outcomes for the movement comparison.

## Bounded movement comparison

Validate the E313 signed movement model against all 70 unchanged
E122 updates on 7597–7666, including the roof exit and right-pipe
support. Use the E025 terrain map loaded by E313. Run to 7666 from
the same verified starting state for every edited history.

1. Hold Right+B up to the preparation update immediately before the
   chosen launch. Use Right+B or Left+B for that single preparation
   update. Cross every launch on 7607–7622, every one-to-three-update
   A hold, a Right+B or B glide, a brake start from launch through
   7631 inclusive, and a sustained Left or Left+B brake. This gives
   6,720 base schedules before deduplication.
2. For each launch and hold pair, keep up to two distinct base
   histories. Take the best support or bypass by optimistic return
   and the closest falling corner pose. For the corner comparison,
   use the closest airborne descending pose in Y32–44, rank by
   distance from X957, then by the optimistic return and frame.
   Omit missing observations and duplicate controller histories.
3. For each retained history, use the E313 free arc to choose the
   first downward Y32 and Y44 updates and the update eight frames
   before downward Y32. Independently choose neutral, Left, Right,
   or Left+Right on each of those three updates. Hold B, preserve the
   scheduled A bit, and resume the base controls on other updates.
   This gives at most 6,144 variants and 900,480 total movement
   advances even if every schedule is stepped from frame 7596.

Measure falling roof-lip clearance, roof reland, side collision,
westward movement at Y56–63, first grounded pipe support at Y128,
and the first airborne Y>132 bypass if there is no earlier support.
Rank pipe supports and bypasses separately using E131's optimistic
westward bound through 7710, with raw acceleration 2 per update,
maximum westward raw speed 40, and a required X≤812.9375. Record
the best bound and earliest contact separately. An airborne bypass
uses the same generous bound even though the path may still be
blocked at pipe level.

Select up to eight distinct leaders spanning return pace, early pipe
support and early falling-lip clearance. Replay them through 7666
in the native harness with original and restored inputs and a cap of
8,500 native advances. Compare movement and warp lock on each update.
Pin up to two qualifying or meaningfully distinct witnesses in
FCEUX from power-on after coordinating the playback slot. Define a
controller continuation to the Down latch and playable split if a
verified return state clears the necessary bound. Keep bulk evidence
under `local/experiments/E330/`.

## Result

The movement calculation matches all 70 unchanged E122 updates.
It evaluates 6,528 distinct base histories and 4,736 steering
variants drawn from 74 base histories, for 788,480 advances after
deduplication. All 560 movement updates in the eight native replays
match the model and retain warp control 6. The native E122 control
matches all 71 pinned full-RAM samples.

| Observation | Frame | Position | Raw X speed | Optimistic X on 7710 |
| --- | ---: | --- | ---: | ---: |
| Earliest falling roof-lip crossing | 7626 | X957/Y29 | +39 | — |
| Earliest right-pipe support | 7655 | X955.875/Y128 | −13 | 828.9375 |
| Best right-pipe support by return pace | 7658 | X947.5/Y128 | −16 | 825.75 |
| Best airborne pipe bypass by return pace | 7652 | X964.6875/Y133 | −24 | 823.1875 |

The [best support](candidates/best-support.fm2) uses Left+B on 7610,
Right+B with A on 7611–7613,
then Left from 7616. It clears the falling corner at X957/Y33 on
7634 at raw +8 without a roof reland. The roof side restricts
leftward movement on 7636–7637. Mario starts moving west on 7640
and reaches the right pipe at X947.5/Y128 on 7658. Its return
projection misses the mouth by 12.8125 pixels. The support comes
one update earlier than E122's at a position 9.75 pixels farther
east and with eight fewer units of westward raw speed. Across the
1,694 distinct supports and 2,555 bypasses, none reaches the
optimistic bound by 7710.

The [earliest lip crossing](candidates/early-lip.fm2) uses a single A
update on 7607 and Left from 7626. Mario is three pixels higher on
screen than in E315 and still moving east at raw +39. The east wall
stops him on 7637 at X978.9375/Y73 and he passes below pipe height
east of the right pipe. Pinned original-start FCEUX matches all 71
2 KiB RAM samples from the native replay of each selected witness.
[Compact evidence](evidence.json) records hashes and contact frames.

```sh
python3 -B experiments/E330-four-two-late-short-roof-hop/late_short.py check
python3 -B experiments/E330-four-two-late-short-roof-hop/late_short.py screen
python3 -B experiments/E330-four-two-late-short-roof-hop/late_short.py native
for case in best-support early-lip; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
    experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E330-four-two-late-short-roof-hop/candidates/$case.fm2" \
    --out "local/experiments/E330/fceux-$case-001" --start 7596 --end 7666
done
python3 -B experiments/E330-four-two-late-short-roof-hop/late_short.py report \
  | diff -u experiments/E330-four-two-late-short-roof-hop/evidence.json -
```
