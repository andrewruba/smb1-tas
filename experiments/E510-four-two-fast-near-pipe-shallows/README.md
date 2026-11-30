# E510 · Test short near-pipe arcs on the fastest 4-2 shore

R000 is the timing reference. E130's fast floor stands at
X1103.0625 on 7038 with 112 camera pixels. E136 clears both
pipes at cap and reaches X1310.5 on 7121, 36.625 pixels
ahead of E500's gap-123 line. The same E130 start can enter
the first pipe's Y144 body, but E409's later clearance
spends the lead at only gap 125. E136 tested longer first
jumps. Shorter holds may change where Mario first descends
onto the pipe and how soon a new A jump is available after
a real camera hold.

## Bounds

1. Authenticate E130's fast floor, E136's capped crossing,
   and E500's wider shore. Read verified `CheckForJumping`,
   `JumpSwimSub`, `DoFootCheck`, `ImpedePlayerMove`, and
   `ScrollHandler`. Compare their actual cap pace, X, height
   and camera margin. Verify the near-pipe tiles at X1152.
2. From 7038 on E130, hold Right+B and start A on 7039–7047
   for 1–7, 9, 10, 12, 13 or 15 updates. Include a single
   preceding Left+B on 7040–7047. These A lengths are outside
   E136's first screen. The E130 low-body tests also changed
   later alignment and return input. Observe the actual first
   stop, shallow Y128 support, body footing and plant clearance
   through 7081. Allow 204 changed histories and 16,000 native
   moves including the restored control.
3. Select up to six actual useful stop or support histories,
   favoring a larger gap than 112 at a lead over E500 and a
   different shallow or interior pose. Test one to three
   Left+B, Left+Right+B, B-only or Right+B updates from an
   actual first reset, plus up to four fresh rehop durations
   from retained genuine Y128 or Y144 support. Allow at most
   96 changed histories and 14,000 moves through 7110. Keep
   plant, run pace, side hold, and real released gap together.
   An end state at ordinary cap must still have enough time
   and camera room to reach X1348 on 7160. Use a favorable
   remaining movement allowance for branch selection only.
4. Pin up to one new useful state from the original start in
   FCEUX. A convincing joint state earns the intended source
   replay by 7160, World 8 by 7710 and playable 8-1 by 7912,
   followed by the calibrated displayed axe. Preserve commands,
   controller 2 and opposing directions. Keep bulk data under
   ignored `local/experiments/E510/`.
