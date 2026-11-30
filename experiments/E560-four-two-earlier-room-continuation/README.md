# E560 · Carry the earlier gap-132 source through the World 8 room

R000 is the timing reference. E558 verifies the intended
47/0 pipe on 7167 and first playable room control on 7242.
E551's matched gap-132 branch enters on 7168 and becomes
playable on 7243. In both, Mario starts at X24/Y176 with
zero speed. E122 and E518 start on 7236, enter World 8 on
7711 and become playable in 8-1 on 7933. An absolute
shift of the inputs could preserve the E558 lead even
though the first usable lives-screen interval stays put.

The stock initial floor at X64–79 has a real gap. E122
uses a low-speed first hop, lands and gains raw 26 before
its running jump over the gap. E123 varies the late
terrain launch and the repeated opening preparation.
Test the two different roles of the first low hop's
landing and its first grounded acceleration row, which
can change the force and facing of the gap launch.

## Bounds

1. Authenticate both source movies, zero-scroll 47/0
   descents, first playable samples and both pinned donor
   continuations. Copy only controller 1 from E122's
   World 8 movie or E518's force-matched high-pipe movie,
   beginning on each source's first update after ready.
   Map donor 7237–7714 to E558 7243–7720 or E551
   7244–7721. Run the four matched continuations through
   7940 in at most 21,000 native advances. Restore each
   source's original later inputs. Measure first high
   footing, roof, warp control, World 8 latch, the 7710
   position and actual playable 8-1.
2. From the E558/E518 relative continuation, keep the
   donor through original 7257. Independently select
   the eight ordinary horizontal/B masks on its 7258
   landing and 7259 first grounded update. Try the
   running gap jump on donor-relative 7260, 7261 or
   7262, keeping the original final held A update.
   Restore all other donor inputs. Compare up to 192
   changed schedules and 23,000 native advances through
   donor-relative 7332. Keep the launch receipt, raw-40
   gap clearance, and the measured pace and first Y112
   footing. A genuine useful phase or lead earns at most
   two complete continuations to 7940 with 10,000 total
   further native advances.
3. Pin the matched E558/E551 route and at most one
   distinct useful varied continuation from original
   start in FCEUX through 7940. Require valid source
   descent, actual World 8, and actual 8-1 control.
   Measure the full calibrated axe only if the movie
   reaches the earlier playable split. Keep any verified
   local room gain distinct from scoring the 4-2 rule.

Preserve both controller ports, FM2 commands and opposing
directions. Keep bulk output under ignored
`local/experiments/E560/`.

## Results

Both retimed E122 continuations match all 475 comparable
room motion samples at their respective relative dates.
The two E518 continuations match all 395 samples in the
recorded high-pipe window. E518 advances the first raised
footing by two updates on each route. It ties the E122
roof, room exit and playable split on each arrival.

| Checkpoint | Earlier E558 | Matched E551 |
| --- | ---: | ---: |
| Intended room playable | 7242 | 7243 |
| E518 first Y112 footing | 7322 | 7323 |
| Warp activation | 7602 | 7603 |
| X on the 7710 gate | 830.1875 | 832.6875 |
| World 8 latch | **7717** | **7718** |
| Lives-screen timer starts | 7773 | 7774 |
| First timer decrement | 7788 | 7788 |
| Playable 8-1 | **7933** | **7933** |

The [retained E558 continuation](candidates/e558-matched-room.fm2)
matches 699 native observations in original-start FCEUX.
The matching E551 control agrees with 698. Both keep 47/0
through source descent. E558 carries the one-update source
lead to World 8, covering another 2.5 pixels by 7710.
Both reach the same lives-screen decrement and playable
8-1 update.

The 192 gap-launch schedules take 21,813 native advances.
Two tie the same X62.0625 at cap and X182.0625/Y112 on
7322 with identical motion. The other schedules lack
the matching cap-paced first footing. Neither the
comparison nor the added launch preparations reach World
8 by 7710 or save the 4-2 frame rule.

```sh
set -o pipefail
experiment=experiments/E560-four-two-earlier-room-continuation
python3 -B "$experiment/room.py" --pin | diff -u "$experiment/evidence.json" -
```

[Evidence](evidence.json)
