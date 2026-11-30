# E532 · Combine the faster right-pipe start with the direct return

R000 is the full-run timing reference. E518's two-jump return
reaches World 8 on 7711. E530's direct jump passes the middle
pipe and enters on 7712, but it is 33/16 pixel farther east
than E518 on 7710. E530 keeps the initial two preparation
rows fixed or changes one grounded row. E486 bounds the
earlier 7710 latch from this support without assuming a
particular jump. Measure which part of its horizontal
allowance is compatible with the new one-jump route.

## Bounds

1. Authenticate the original-start E518 7659 support and the
   E530 direct tape through 7712. Verify the loaded roof and
   pipe tiles against E025 and reproduce the ordered right
   and left pipe movement and head contact. Read the verified
   `OnGroundStateSub`, `X_Physics`, `JumpSwimSub`,
   `HeadChk` and `HandlePipeEntry`. Keep the intended 47/0
   source, warp control 6 and camera X770.
2. Starting from E518's X937.75/Y128, raw −24 pose on 7659,
   vary effective grounded direction and B inputs until a
   fresh A on 7660–7672. Keep each exact right-pipe state,
   including force and facing, and one actual input prefix.
   At the launch compare Left+B+A, Right+B+A, Left+Right+B+A
   and A+B alone. Use Left+B afterward and compare each
   continuous A length 1–32. After A, keep only paths with
   no later lateral correction in the aiming comparison.
   Score the westmost 7710 direct approach and test an
   independent Down on 7710, 7711 and 7712 through the
   ordered pipe probes. A direct route must have no
   intervening middle-pipe or floor support. Allow four
   million total transitions and 90,000 live right-pipe
   preparation states per date. Prune only by a favorable
   westward pace bound for the 7712 mouth. Report any
   unfinished date without inferring a limit for it.
3. Replay up to four new leaders with a measurable advance
   over E530 or an earlier proper latch, with at most
   8,500 native advances through 7714. Pin one useful
   trajectory from the original start. Score the actual
   earlier World 8 latch by 7710 and playable 8-1 by 7912
   before claiming a saved frame rule. An earlier playable
   split also needs the calibrated displayed axe. Preserve
   FM2 commands, the two controller ports and opposing
   direction inputs. Keep bulk traces under ignored
   `local/experiments/E532/`.

Results pending.
