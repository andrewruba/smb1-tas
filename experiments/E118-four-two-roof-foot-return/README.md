# E118 · Turn inward during the 4-2 warp roof drop

R000 remains the parent record at 17,868 displayed frames. The
[E117 roof drop](../E117-four-two-interleaved-source-brake/candidates/earlier-world-eight-pipe.fm2)
enters the World 8 pipe on 7712 and starts 8-1 on 7933. A pipe
entry by 7710 may reach playable 8-1 on 7912. Score the actual
playable split and verify any timing gain from power-on in pinned
FCEUX through the displayed axe and ending.

## Corner contact and bounded route search

Replay E117 through 7597 at X882.0625/Y32, raw speed 40, force
72 and camera on the normal warp-room route. E117 is at
X958.4375/Y56, raw speed −5 on 7642 and lands on pipe support
on 7660 at X937.75/Y128, raw speed −24. Its actual position on
7710 is X817.75/Y121. Pipe entry needs both feet at the
mouth and grounded Y128 on the Down input.

`ChkMoveDir` updates moving direction from raw X speed before
`PlayerBGCollision`. `DoFootCheck` uses that direction for the
one-pixel correction when a descending foot meets the roof with
the Y low nibble at least five. In this range the left foot at
X+3 overlaps the roof at integer X≤956 and Y37–47. An incoming
Left correction can move Mario east and clear his speed. A
Right pulse on the next update may reverse the correction while
he is still descending. Test the net position and subsequent
leftward speed. A correction in isolation has no timing score.

Use a fixed witness to test the contact hypothesis. On the E117
prefix, add Right to the B-only rows 7602, 7605, 7607, 7610,
7613, 7615, 7618 and 7621. The modeled force is then 112 on
7623. Hold Left+Right on 7624, neutral on 7625, then A, Right+A
and Left+A on 7626–7628. Hold Left through 7653. Compare Left,
neutral, Right for one update, and Right for two updates on
7654, then resume Left. The model predicts X956.875/Y39,
raw speed 0 on 7653 after the first contact. Right on 7654
may produce X955.9375/Y43 and reverse the direction of the
correction. Even that predicted contact is too late for 7710.

Find whether this contact or a quicker clear drop occurs earlier.
After 7597 keep raw speed 40 using Right+B and B-only. At each
possible first brake on 7621–7628, take one representative
per calculated fractional acceleration byte, using `ImposeFriction`
with add 228 for Right+B and subtract 208 with B-only when the
old byte is at least 208. Test Left+Right on that brake frame,
then neutral until a jump two to five updates later. Hold A for
one, two or three updates. After the first A update, use A only
or Right+A followed by Left+A on the third update if held. Use
Left after releasing A, through 7666. This tests short jumps
after multiple grounded braking updates. E094's late-hop sweep
only prepared the update immediately before launch.

As a separate control, neutral on 7658–7660 should preserve the
parent's landing X/Y and raw speed while changing force from 32 to
0. The modeled early acceleration gain is only 1/16 pixel.

Keep one history per complete sequence, plus the automatic
parent and a restore comparison in each batch. Brake windows
7621–7624 and 7625–7628 run separately, with 744 and 840 changed
histories and 124,766 total allowed frame advances. Read the position, direction,
Y speed and side collision timer for the first shallow roof
contact, first leftward drop and first support. A grounded
state with `X − 2.5 × (7710 − frame) > 812.9375` cannot
reach the mouth by ordinary horizontal movement. A shallow
contact that occurs early enough to change the continuation,
or a support that passes that necessary bound, earns a small
separate continuation. Preserve other movie rows, controller 2
and original commands. All observations use stock NES game
state read from controller-driven replays.

```sh
python3 experiments/E118-four-two-roof-foot-return/scout.py early --check
python3 experiments/E118-four-two-roof-foot-return/scout.py late --check
python3 experiments/E118-four-two-roof-foot-return/scout.py early
python3 experiments/E118-four-two-roof-foot-return/scout.py late
```

Full trial logs and unselected movies stay in `local/experiments/E118/`.

## Result

Both batches completed all 1,584 changed histories and checked
69 restored parent updates each. The [two-Right witness](candidates/two-west-corrections.fm2)
confirms the corner correction. Left on 7653 clears Mario's
speed at X956.875/Y39. Right on 7654 and 7655 gives two
consecutive westward corrections to X955.9375 and X954.9375.
The Left control is at X958.875 on 7655, a 3.9375-pixel
difference. At 7666 both are at X953/Y93, and the two-Right
witness has less leftward speed. Its inherited return is at
X927.9375/Y122 on the 7710 gate.

The short jumps produced 69 new pipe-support observations. The
[best support](candidates/earliest-pipe-support.fm2) lands on
7657 at X951.75/Y128 with raw speed −24, three frames before
E117's roof drop. Even immediate full left speed would reach
only X819.25 on 7710, 6.3125 pixels east of the mouth. None
of the new supports earned a retimed pipe continuation.

Using [neutral during the capped fall](candidates/capped-fall-coast.fm2)
keeps the E117 landing on 7660 and changes force 32 to 0. It
carries a 1/16-pixel advantage through the return. On 7710 it
is at X817.6875/Y121, 4.75 pixels east of the mouth. It enters
the World 8 pipe at X812.6875 on 7712, matching E117's entry
frame. No earlier pipe entry or finish was measured.

Pinned FCEUX 2.8.0 verified the three selected movies from
power-on through 7714. All 33 overlapping full internal RAM
samples match the native scout. The [compact evidence](evidence.json)
can be regenerated and checked with [catalog.py](catalog.py).

```sh
for label in two-west-corrections earliest-pipe-support capped-fall-coast; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E118-four-two-roof-foot-return/candidates/$label.fm2" \
    --out "local/experiments/E118/fceux-$label-001" --start 7597 --end 7714
done
python3 experiments/E118-four-two-roof-foot-return/catalog.py
```
