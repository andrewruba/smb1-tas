# E263 — Measure platform carry added to Mario’s own horizontal movement

Ordinary horizontal movement uses signed raw speed in units of 1/16
pixel per update. The running cap is 40. `PositionPlayerOnHPlat`
adds the platform's integer step to world X after Mario's own movement
and stores that amount separately. Test whether those movements can
combine to exceed 2.5 pixels in a real controller replay while preserving
Mario's own speed. This branch is already later than R000's first-room
pipe on 15747. The score is actual displacement and retained support.

Use the archived E027 `carry-brake15647-h12.fm2` from
`local/experiments/E027/carry-boundary-001/candidates/`. Match its exact
15749 observed position at X1071.1875/Y176, raw speed zero, on horizontal
platform slot 4. The unchanged route shows a +1 carry on 15778–15782.
Run one changed native V2 trial with Right+B and A released on 15750–15782,
and include direct and restored controls. Keep controller 2 and all other
rows intact. Compare full X, signed raw speed, platform displacement and
support on every update. The source calculation predicts raw +25 on
15778 and a combined +2.5625-pixel move if the platform still supports
Mario. Independently verify the changed movie from power-on in pinned
FCEUX if it supplies the measured witness. Keep bulk files in
`local/experiments/E263/`.
