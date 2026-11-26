# E021 — 5-2 vine over the gap

Research parent: HappyLee/Mars608 warpless3728M, original-start SHA256
`a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423`.
In native reference replay, 5-2 starts34846, the normal route passes vine X1360
without activating it, and 5-3 starts36926. Mario is big/fire (size0/status2).
Facing0 predicts X1498, within gap1472..1535 after brick row1424..1471/Y128.
Need an actual attachment, sufficient camera and height, and landing beyond
the hole; source calculations alone establish none of these.

First commit a diagnostic observation: branch35348/end35349, inherited noop
only (one configured entry), with original parent. The current ground/ceiling
geometry requires inspecting collision tiles before designing the approach.
E021 native worker now retains a branch RAM snapshot and screenshot for all
future runs, without modifying any game state or input. Prior manifests keep
their original worker hashes. The diagnostic does not claim a changed route.

Per-vine ceiling4096 entries from the root plan. Adaptive approach, attachment,
teleport and landing families will be specified and committed separately.
