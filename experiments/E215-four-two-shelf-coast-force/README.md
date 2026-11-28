# E215 · Vary the running remainder before the 4-2 brick strip

E122 enters the correct source pipe on 7161 and the World 8 pipe on
7711. A correct source latch by 7160 can test the estimated 7710 cutoff
for playable 8-1 on 7912. The actual next playable level and the
calibrated original-start displayed axe decide any run-time saving.

## Starting state and hypothesis

Start from E130's original-start [earlier-thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
through 6850. It shares all input rows through 6885 with the pinned
[earlier shelf landing](../E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2)
and all rows through 6922 with the pinned
[fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2).
Their original-start FCEUX traces show 35 capped airborne Right
updates on 6851–6885 and 35 on 6887–6921. Both directions of motion
and facing are right. At the ends of the jumps Mario lands on 6885 at
X720.5625/Y112 and on 6921 at X810.5625/Y176, at raw speed 40.

The verified `LRAir` and `ImposeFriction` paths make Right add 228
to `$0705` modulo 256 while actual speed remains capped. Airborne
coasting skips that addition. Removing one Right input while keeping
A and B changes the predicted force remainder by −228 mod 256, so
64 consecutive removal counts span all 64 remainders divisible by four.
The fixed launch on 6886 and running step on 6922 also leave speed 40
on the retained line. The real game observations will check the same
position, height, facing and camera at both landings and the force on
6922. This carries the remainder to the second-strip contact instead
of varying only the inputs after it as in E195.

The [E130 low route](../E130-four-two-shelf-descent/README.md) reaches
X864.875/Y134 at camera 745 on 6948 after its last inward correction.
On 6963 it reaches X876.75 while the camera is still held at 745. One
quarter pixel would set 132 integer pixels of separation. Its X916.8125
at raw speed 40 on 6982 already clears the position cutoff, with 131
camera pixels. The earlier fractional change may alter the exact
second-strip contact and the running restart after it.

## Finite controller comparison

For n=0 through 63, clear Right on the last n updates of the ordered
list 6851–6885 and 6887–6921. Keep A and B exactly as recorded. Leave
the fresh jump on 6886, the running step on 6922, and all other approach
rows unchanged. For each count use one of three side timings. Keep the
isolated Right+B pulse on 6947, move it to 6946, or move it to 6948.
When moving it, leave B alone on 6947. Retain the continuous Right+B
restart on 6949 and all other inherited inputs. Keep controller 2,
reset commands, and the rest of the original-start movie.

The 191 distinct changed schedules plus the automatic parent and
restoration check end at 6982, with a ceiling of 32,326 native advances.
Record the capped motion and force through 6922, the last side correction,
the final held update with timer 1, and camera separation and X on 6982.
Measure a 132-pixel hold using integer player X minus camera X while
the camera remains held. A live route on 6982 needs at least X911.625
and 132 integer pixels of separation to qualify for the ordinary source
approach. A qualifying route earns original-start FCEUX verification and
a separately defined carry across the gap and into the correct pipe.

The preflight verifies the exact movie, trace and source hashes and
checks the bounded harness configuration without gameplay. Generated
configs, unselected movies and full observations stay under ignored
`local/experiments/E215/`.

```sh
python3 experiments/E215-four-two-shelf-coast-force/coast.py check
python3 experiments/E215-four-two-shelf-coast-force/coast.py play
python3 experiments/E215-four-two-shelf-coast-force/coast.py inspect
```
