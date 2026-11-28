# E144 · Follow the last 8-2 Koopa into the west gap

R000 starts 8-3 at 13122 and finishes in 17,868 displayed
frames. A lower foothold can earn a continuation toward the
full flag ending and the 13101 split. The measured split and
an original-start finish remain the scoring conditions.

E143 reaches the gap west of the isolated X3248 column but
loses speed on repeated side contact. The E015 slot-zero
movie instead demotes the last Paratroopa on 12293 at
X3212.375/Y96. The walking Koopa reaches X3232/Y192 on 12330
and X3229/Y208 on 12335. Mario has already landed atop the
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
