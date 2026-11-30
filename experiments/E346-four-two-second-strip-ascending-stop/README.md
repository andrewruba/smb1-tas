# E346 · Screen an ascending side stop at the second 4-2 brick strip

E311 enters the intended source pipe on 7161, the World 8 pipe on
7711 and starts playable 8-1 on 7933. A bridge continuation needs
132 camera pixels and at least X911.625 on 6982 to test an earlier
intended source pipe. The goal remains source latch by 7160,
World 8 pipe by 7710 and actual playable 8-1 by 7912, followed by
a calibrated original-start check of the displayed axe.

## Starting point and hypothesis

Use the original-start pinned E130 fast descent at X810.5625/Y176,
raw speed 40, camera X698 on 6921. E154's rising side stop sets
the camera timer early enough to make its first invalid descending
foot response east. The verified witness stops at X852.0625
with camera 741 and makes seven inward foot responses, but
misses the inner X862 side threshold. A deeper or longer-lived
floating-strip contact could change this. E340 sampled fixed
launch steering and ran 24 selected exact recoveries from
different geometries. Keep every admitted continuous dry approach
from this measured floor in a relaxed precontact screen and
rank the actual held-offset and pace bounds jointly.

Read the verified PRG0 `JumpSwimSub`, `LRAir`, `ScrollHandler`,
`DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove`. The right
side probes X+13/Y+24 and stops a rightward mover. The right foot
probes X+12/Y+32, skips an upward obstruction and can correct east
after motion switches left. The next west side probe at X+2
needs integer X862. The later forced camera hold is the claimed
mechanism. No projection alone earns a timing claim.

## Bounded comparison

1. Reproduce the relevant pinned E130 and E154 probe orders,
   vertical traces and camera movement. From 6921 compare takeoffs
   on 6922–6928, all distinct continuous A holds up to 32 updates
   and each ordinary dry launch class. Grant up to raw 40 forward
   ground movement before launch and any nonnegative horizontal
   increment up to the class cap before first contact, holding
   the measured unimpeded 112-pixel camera offset. Stop precontact
   arms at a solid head or foot, or at the first side stop. The
   target is an ascending right-side stop with one or more deep
   descending foot samples left in the same dry arc.
2. Grant any raw acceleration of at most two units per update
   after the side stop, real correction/reset order and sign
   restrictions, a continued camera hold or a refresh at a valid
   correction. End branches that change the vertical arc or leave
   the measured corridor and report this scope. After the last
   possible brick response, grant two raw acceleration units
   per update up to 40 and compare X minus camera on the retained
   hold and forward X on 6982. Use at most 18 million relaxed
   movement attempts and 150,000 states per layer.
3. If a profile passes, retain up to four distinct actual
   stop geometries. Run at most 1,000 native changed inputs and
   75,000 advances to scout the qualifying launch date and A
   hold, with zero or one ground preparation (Left+B or
   Left+Right+B), zero or one independent airborne coast/brake
   pulse of one to six updates, and the E154 inward foot policy.
   Compare full native and pinned control RAM. Apply E340's exact
   post-stop movement and recovery recurrence to up to 12 actual
   promising starts, with at most four million further modeled
   moves and 160,000 states per layer. Native-replay up to six
   improved holds through 6982 and pin the strongest useful new
   observation from the original start. Any measured bridge pass
   earns a separately bounded source pipe test. Preserve the
   original commands, simultaneous directions and controller 2.

Retain only compact evidence and selected FM2s here. Keep full
trial dumps and inactive exports under ignored `local/experiments/E346/`.
