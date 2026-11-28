# E221 · Carry the alternate 8-4 outbound jump into a camera recross

R000 enters the water pipe on 16549, reaches playable water on
16719 and finishes on displayed axe frame 17868. A one-frame
lead needs the actual pipe latch with destination 2/0 by 16548,
playable water by 16718 and an earlier calibrated displayed axe
with the ending verified from power-on.

## Archived setup

E213's earlier west-floor route makes a different outbound jump
over the water pipe. On 16501 its archived movies supply 85
distinct X, camera and movement tuples on the east Y128 floor.
None exactly equals one of E139's 128 starting tuples used in
E173. E213's own calculation starts after selecting water. E219
changes the cap on the first grounded camera step, selecting water
as early as 16503 at raw speed +24. Its strongest observed
return still misses by 20.75 pixels. E212 varies height and
camera in real gameplay, beginning from R000 at 16459. It
cannot inherit the E213 jump that already took off on 16449.

Use the saved `r1-j16449-a27-f1-c1-b16491` original-start movie
as one measurable example. On 16501 Mario is on Y128 at
X3445.8125, raw/cache +21, horizontal force 20, facing left,
moving right and camera X3333. In the ordinary turn arithmetic,
applying E173's leading four-update schedule gives the following.
These are predictions from the measured ground pose.

| Frame | Mario X | Raw movement | Force | Camera X |
| --- | ---: | ---: | ---: | ---: |
| 16515 | 3456 | +1 | 148 | 3344 |
| 16516 | 3455.9375 | −1 | 244 | 3344 |
| 16532 | 3441.6875 | −26 | 204 | 3344 |

The generous horizontal continuation reaches X3404.3125 on
16548, 5/8 pixel west of the latest mouth position. The camera
is one pixel short before the turn heads back west. A positive
step across X3456 can accrue the missing pixel from this path
without moving the peak X beyond 3456. E133 observed that
second positive crossing from a different one-update hop.
Its comparable route was 4.875 pixels east of the deadline.
Here the cost of the extra reversal must still leave enough
leftward speed and time to land on the pipe.

## Finite comparison

**Turn preparation.** Confirm hashes for the E213 east archive
and all 85 selected movie prefixes. Preserve commands, controller
2 and simultaneous directions. Rebuild each archived game's
input rows through 16501 byte-for-byte with the ordinary
harness before any trial. Test the E173 combinations of Left,
Right and B for one or two grounded updates after 16501. The
four fixed groups launch on 16503 or 16504 and hold A for four
or five updates. Use only the 16–24 cached speed band after
preparation, the band that creates the archived four/five-update
turn geometry. The model grants loaded flat terrain, open side
bits and free camera scroll except for its ordinary integer
advance rule. It uses the slower airborne cap until the observed
game's movement logic changes it. It uses E173's checked landing
ages of 27 and 28 updates after the launch, respectively.
The actual game may take a different path.

Test all four in-air horizontal masks through landing, then
all eight Left, Right and B masks on the floor through 16532.
Keep the most advanced camera for equal X and equal complete
horizontal movement states in a frame. Score loaded candidates
at camera X3345. The position projection grants two raw units
of westward acceleration per remaining update up to the cap
of 40, and suitable geometry to land and press Down. Its exact
cutoff is X3404.9375 by 16548. Retain positions within the
existing eight-pixel search envelope. Limit each of the four
groups to 30 million modeled updates and one million states
in a layer. A limit reports an incomplete comparison.

**Native return.** If any loaded candidate is within two
pixels of the generous cutoff, use up to eight of the closest.
Otherwise use the best loaded candidate of each completed
hold and launch group. Continue each exact history from its
16532 turning pose with immediate Left+B+A, or with a one-frame
Right or Left+Right preparation before Left+B+A. Hold A for
five through eight updates. Use Left+B afterward through 16547,
optionally changing to B alone from 16545. Use Down or
Left+B+Down on 16548 and Down alone on 16549–16550. Resume
R000's input on 16551 and observe through 16723. This is up to
384 changed histories and at most 149,163 native updates including
the direct and restored R000 controls. Check that the selected
arc reproduces the observed original prefix and modeled floor
pose. Measure actual selection of 2/0, normal castle control to
pipe entry state 3 on the Y80 mouth with both feet aligned,
and state 8 in water with destination 2/0.

A best new return pose earns a pinned original-start FCEUX
observation. A qualifying real water arrival earns a separate
complete original-start continuation and calibrated axe timing.
Only verified finish timing can establish a time saving.

```sh
python3 experiments/E221-eight-four-outbound-turn-recross/turn.py check
python3 experiments/E221-eight-four-outbound-turn-recross/turn.py screen
python3 experiments/E221-eight-four-outbound-turn-recross/turn.py play
```

Generated trials and unselected movies stay under ignored
`local/experiments/E221/`.

## Result

All four turn groups complete, covering 13,108,892 modeled
updates. The closest camera-eligible four- and five-update
turns tie at X3444.25 on 16532 with raw speed −25 and force
108. The relaxed position on 16548 is X3407.3125, **2.375
pixels east** of the water mouth. E173 and E141 retain the
closest modeled miss at 15/16 pixel. The candidates in this
comparison use a different outbound jump and starting force.

The best candidate of each group supplies 48 native return
histories, 192 in total. All 192 match the archived 16501
starting state and their chosen 16532 horizontal movement,
Y128 support and camera. Each selects water on 16516 while
moving east from X3456.9375 to X3457, a direct positive
crossing. The actual camera reaches X3345 and the destination
changes to 2/0. The two-pixel selection rule yields four
diagnostic return preparations because no pose qualifies
within two pixels.

The [closest native return](candidates/closest-return.fm2)
reaches X3411.5625/Y78 at raw speed −39 on 16548, **6.625
pixels east** of the pipe mouth. It first lines up over the
mouth at X3404.25/Y80 on 16551, three updates after the earlier
entry deadline and one after the last scheduled Down.
None of the changed histories enters the pipe or reaches
playable water through 16723. The direct and restored R000
comparison still enters on 16549 and reaches playable water
on 16719.

Pinned FCEUX confirms the strongest actual return from
power-on through 16723, matching all 27 overlapping full-RAM
samples with the native comparison. No timed improvement
or earlier finish occurred.

[Compact evidence](evidence.json)

```sh
python3 experiments/E221-eight-four-outbound-turn-recross/catalog.py \
  | diff -u experiments/E221-eight-four-outbound-turn-recross/evidence.json -
```
