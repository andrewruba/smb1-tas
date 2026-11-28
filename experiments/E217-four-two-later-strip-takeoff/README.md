# E217 · Reach the second 4-2 brick strip with a later running jump

E122 enters the correct source pipe on 7161 and the World 8
pipe on 7711. A correct source entry by 7160 can test the
conditional earlier playable 8-1 boundary. R000's displayed axe
is 17,868. The actual next playable section and original-start
finish determine any saving.

## Starting pose and hypothesis

Use the pinned E130 `fast-descent.fm2` through 6921, on the
lower floor at X810.5625/Y176 and raw speed 40. E151's 6925
running jump clears over the side sample while still rising,
then uses descending foot contacts to steer inside the X864
brick. The last held update on 6964 is 5/16 pixel short of
camera separation 132. The earlier E130 approach has more
running room after the hold and is one quarter pixel short.
E214 changes a hop after the last contact. E215 changes the
remainder and a corner press on the 6924 approach.

A takeoff on 6926 or 6927 would keep the side probe low for
an additional update or two. Brake earlier in that jump to
keep the right side probe west of X864 until Y falls below
120 on the rise. Then release the brake to advance before
the first descending foot check. `JumpSwimSub` chooses the
running arc from the launch speed and A hold. `DoFootCheck`
uses moving direction on an invalid landing, and the last
inward response resets the camera timer. A later contact may
leave a different depth or acceleration remainder even
where the inherited recovery has insufficient camera margin.
Later contacts spend some of the available running lead, so
score position and separation together.

## Fixed comparison

Use fresh A on 6926 or 6927, held for 10, 11 or 12 updates.
Choose Right+B or Left+B on the preceding update. Begin Left+B
braking on the launch update or 1, 3 or 5 updates later,
holding Left for 3–8 updates. Coast for 0, 1 or 3 updates
after the brake, then run right. Give Left+B at launch plus
17 or 18, coast with B after that until the Right+B restart
on launch plus 25. Apply four Left+Right+B floor inputs
starting on launch plus 36. Preserve the chosen A hold,
remaining movie inputs, commands and controller 2.

Each launch has at most 864 changed histories and one
automatic parent and restoration check. End on 6982, with at
most 59,747 native advances per launch. Record the first stop,
last contact, last camera hold and live position on 6982.
Require at least 132 integer pixels of separation and
X911.625 on 6982 before a new gap-to-pipe test. A new
competitive last contact can be checked separately with the
E214 late-floor model. Independently replay a selected
new contact from power-on in pinned FCEUX. Bulk output
stays under ignored `local/experiments/E217/`.

```sh
for launch in 6926 6927; do
  python3 experiments/E217-four-two-later-strip-takeoff/late.py "$launch" --check
  python3 experiments/E217-four-two-later-strip-takeoff/late.py "$launch"
done
```
