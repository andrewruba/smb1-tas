# E144 · Follow the last 8-2 Koopa into the west gap

R000 starts 8-3 at 13122 and finishes in 17,868 displayed
frames. A lower foothold can earn a continuation toward the
full flag ending and the 13101 split. The measured split and
an original-start finish remain the scoring conditions.

E143 reaches the gap west of the isolated X3248 column but
loses speed on repeated side contact. The E015 slot-zero
movie instead demotes the last Paratroopa on 12293 at
X3212.375/Y96. The walking Koopa reaches X3232/Y192 on 12330
and X3229.5/Y208 on 12335. Mario has already landed atop the
isolated column by 12308 in that movie. A different retreat
can miss its top, follow the actor downward and test whether
a lower stomp yields a different approach to the ledge.

The existing ground at 12256 is X3119.875/Y176, raw 40 and
force 104. A Left preparation on 12257 projects raw 39 and
facing left. Right+B+A on 12258 restores raw 40 while still
facing left in the air. Left can then brake more strongly.
With Left on 12291–12314 followed by neutral, the predicted
demotion is X3211.6875 on 12293 and the predicted stopping
position is X3232.75 on 12314. The stored enemy contact bit
may still suppress the second stomp. Check the actual actor,
Mario, and collision sample before inferring a bounce.

Branch from the pinned E015 `slot0-completed.fm2` at 12253.
Use Right+B, Left, or Left+Right on 12257. Start the first A
hold on 12258 for 30–33 updates. Start Left on one of
12287, 12289–12295, maintaining the chosen A. Hold Left
through 12304, 12307, 12310, 12313, 12314, 12316 or 12319,
then use Right+B. Also test two fixed phase-zero estimates
with Left preparation, the 32-update A hold, and neutral
after Left on 12291–12314 or 12293–12311. The combined 674
histories run through 12348, retaining controller 2 and all
movie commands. Record slot-zero demotion, western gap fall,
second stomp, any bounce at Y180 or lower on screen, and
lower ledge support. Keep bulk output in `local/experiments/E144/`.

```sh
python3 experiments/E144-eight-two-falling-koopa-gap/follow.py
```

## Observations and replay

All 674 changed histories complete. 226 demote slot zero and
290 reach the west gap. Two changed histories stomp the
demoted Koopa again, both on 12311 at Y111. No changed
history reaches a deep bounce or Y192 ledge support. The
automatic baseline's fresh A on 12343 also triggers the
broad vertical reversal diagnostic. The actor state identifies
that sample as a normal jump and excludes it from the stomp
count.

The [second-stomp movie](candidates/second-stomp.fm2) clears
the slot's contact bit on 12309 at X3236.4375/Y103, one update
after missing the top floor. The next two side responses move
Mario west. On 12311, Mario reaches X3234.4375/Y111, slot zero
enters defeated state 4, and Mario's vertical speed becomes
−4. The resulting bounce leads back to the upper floor.

The [deep follow](candidates/deep-follow.fm2) reproduces the
predicted X3232.75 stop on 12314. On 12334 Mario is at Y203
and the Koopa is at Y205, with its contact bit still set. On
12335 their boxes lose vertical overlap and the bit clears.
Mario continues falling and does not make another contact.

Pinned FCEUX 2.8.0 independently verifies both from power-on
through 12343. All 43 shared full game RAM observations per
movie match native playback. No earlier 8-3 or full-run timing
was measured. [Compact evidence](evidence.json) pins the two
replay observations and original inputs.

```sh
for name in second-stomp deep-follow; do
  cp "experiments/E144-eight-two-falling-koopa-gap/candidates/$name.fm2" "local/experiments/E144/$name.fm2"
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "local/experiments/E144/$name.fm2" \
    --out "local/experiments/E144/verify-$name-repeat" --start 12290 --end 12343
done
```
