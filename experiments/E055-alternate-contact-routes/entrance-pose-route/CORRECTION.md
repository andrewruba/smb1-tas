# Corrected final castle destination coordinate

The initial combined check from `efa4316` rejected the source table's last
castle record. Original `route-records.csv`, `facts.json` and `check.py` remain
unchanged as the failed audit attempt. Use `route-records-corrected.csv`,
`facts-corrected.json` and the root `check_v2.py` for the corrected result.

At stream offset42, `0f 10` explicitly selects enemy page16. The parser advances
the data offset twice and leaves EnemyObjectPageSel set. The following offset44
record `fe e5 e1` therefore does **not** increment the page again despite the
high bit of its second byte (`prg.asm`6888–6920). It is at16*256+240=4336,
with ordinary eligibility camera4033, not X4592/camera4289. The original table
lost the page-selection flag across that control record.

Unchanged R000 evidence independently resolves the disagreement: frame17497
has camera4096, prospective destination229/1 and enemy offset49. Its ordinary
extended parser boundary is4384, sufficient for4336 and insufficient for4592.
The preceding frame17496 still has destination101/1 and offset37. Both rows
are in the pinned E025 full trace; no new replay was needed.

This changes one source coordinate and its derived camera threshold. The set
of destination values and entrance modes is unchanged, as are all35 selected
entrance observations and64 E039 entry durations. In particular the castle
stream still supplies no page16 destination; water remains its ordinary
producer in these streams. The alternate-pose prerequisite conclusions do not
depend on the incorrect coordinate. The frozen source README should be read
with this correction; it is not silently rewritten.
