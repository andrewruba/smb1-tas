"""Offline inventory semantics and archive integrity; no emulator imports."""
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('inventory_report',
    ROOT / 'scripts/report_inventory_events.py')
report = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(report)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def ram_at(**changes):
    ram = bytearray(2048)
    ram[0xe] = 8
    ram[0x770] = 1
    ram[0x772] = 3
    for address, value in changes.items():
        ram[int(address, 16)] = value
    return ram


def observation(frame, ram):
    return dict(frame=frame, ram=bytes(ram), observations=[dict(file='synthetic.csv',
        record=frame, file_sha256='f' * 64, kind='trace')])


def events(rows, kind=None):
    result = [(row['frame'], event) for row in rows if row.get('type') == 'transition'
              for event in row['events']]
    return result if kind is None else [(f, e) for f, e in result if e['kind'] == kind]


class InventoryTransitionTests(unittest.TestCase):
    def transitions(self, *states):
        return report.transitions([observation(frame, ram) for frame, ram in states])

    def test_fm2_buttons_use_native_mask_order_and_preserve_both_ports(self):
        fixtures = [('R.......', 128), ('.L......', 64), ('..D.....', 32),
                    ('...U....', 16), ('....T...', 8), ('.....S..', 4),
                    ('......B.', 2), ('.......A', 1), ('RLDU....', 240),
                    ('R.....BA', 131), ('........', 0), ('R     BA', 131),
                    ('        ', 0)]
        for field, expected in fixtures:
            with self.subTest(field=field):
                movie = ('version 3\n|2|' + field + '|RLDU....||\n').encode()
                self.assertEqual(report.movie_inputs(movie), [(2, expected, 240)])

    def test_first_observation_is_not_a_birth(self):
        ram = ram_at(**{'0f': 1, '16': 18, '1e': 5})
        rows = self.transitions((4000, ram))
        self.assertEqual(len(events(rows, 'observation_boundary')), 1)
        self.assertFalse(events(rows, 'slot_activation_observed'))
        self.assertIsNone(rows[0]['previous_frame'])
        self.assertIsNone(rows[0]['gap'])
        self.assertIsNone(rows[0]['before'])

    def test_inactive_stale_id_and_motion_do_not_activate_slot(self):
        before = ram_at(**{'16': 18, '78f': 1})
        after = before.copy()
        after[0x78f] = 128
        after[0x87] = 90
        after[0xcf] = 32
        rows = self.transitions((4610, before), (4611, after))
        self.assertFalse(events(rows, 'slot_activation_observed'))
        self.assertEqual([(f, e['timer']) for f, e in events(rows, 'timer_reload_observed')],
                         [(4611, 'frenzy_enemy_timer')])
        self.assertFalse(any('initialization' in e['kind'] for _, e in events(rows)))

    def test_item_retirement_reset_and_later_activation_stay_separate(self):
        before = ram_at(**{'14': 1, '1b': 46, '78f': 87})
        reset = before.copy(); reset[0x14] = 0; reset[0x78f] = 0
        birth = reset.copy(); birth[0xf] = 1; birth[0x16] = 18
        birth[0x1e] = 5; birth[0x78f] = 128
        rows = self.transitions((4652, before), (4653, reset), (4654, birth))
        self.assertEqual([(f, e['slot']) for f, e in events(rows, 'slot_retirement_observed')], [(4653, 5)])
        self.assertEqual([(f, e['slot']) for f, e in events(rows, 'slot_activation_observed')], [(4654, 0)])
        self.assertEqual([f for f, _ in events(rows, 'timer_reset_observed')], [4653])
        self.assertEqual([f for f, _ in events(rows, 'timer_reload_observed')], [4654])

    def test_natural_timer_expiry_is_not_reset(self):
        a = ram_at(**{'78f': 2}); b = a.copy(); b[0x78f] = 1
        c = b.copy(); c[0x78f] = 0
        rows = self.transitions((1, a), (2, b), (3, c))
        self.assertFalse(events(rows, 'timer_reset_observed'))
        self.assertFalse(events(rows, 'timer_decrease_observed'))

    def test_gap_does_not_invent_transition_time_or_continuity(self):
        a = ram_at(**{'10': 1, '17': 17})
        b = a.copy(); b[0xf] = 1; b[0x16] = 18
        rows = self.transitions((32, a), (7300, b))
        self.assertEqual(rows[1]['gap'], 7267)
        self.assertEqual(len(events(rows, 'observation_gap')), 1)
        self.assertFalse(events(rows, 'slot_activation_observed'))
        self.assertNotEqual(rows[0]['after']['slots'][1]['active_segment_token'],
                            rows[1]['after']['slots'][1]['active_segment_token'])

    def test_active_descriptor_changes_are_not_proven_replacement_births(self):
        a = ram_at(**{'0f': 1, '16': 18})
        b = a.copy(); b[0x16] = 21
        c = b.copy(); c[0xf] = 129
        rows = self.transitions((100, a), (101, b), (102, c))
        self.assertEqual(len(events(rows, 'active_descriptor_change')), 2)
        self.assertFalse(events(rows, 'slot_activation_observed'))
        self.assertFalse(events(rows, 'slot_retirement_observed'))
        tokens = [r['after']['slots'][0]['active_segment_token'] for r in rows]
        self.assertEqual(len(set(tokens)), 3)

    def test_same_descriptor_does_not_prove_no_hidden_rebirth(self):
        a = ram_at(**{'0f': 1, '16': 18})
        b = a.copy(); b[0x87] = 240
        rows = self.transitions((1, a), (2, b))
        self.assertFalse(events(rows, 'slot_activation_observed'))
        self.assertFalse(events(rows, 'slot_retirement_observed'))
        self.assertFalse(any('confirmed_lifetime' in json.dumps(r) for r in rows))

    def test_raw_boxes_and_masks_are_per_slot_and_not_shared_scratch(self):
        ram = ram_at(**{'3d1': 99, '3d8': 4, '3d9': 0, '491': 128, '492': 0,
                       '6e': 12, '87': 168, '401': 128, 'cf': 184, 'b6': 1,
                       '58': 248, '46': 2})
        ram[0x4b0:0x4b4] = bytes([255] * 4)
        ram[0x4b4:0x4b8] = bytes([10, 20, 30, 40])
        decoded = report.decode_ram(bytes(ram))
        self.assertEqual(len(decoded['slots']), 6)
        a, b = decoded['slots'][:2]
        self.assertEqual((a['offscreen_mask_raw'], b['offscreen_mask_raw']), (4, 0))
        self.assertEqual((a['collision_bits_raw'], b['collision_bits_raw']), (128, 0))
        self.assertEqual(a['bounding_box_raw'], [255] * 4)
        self.assertEqual(b['bounding_box_raw'], [10, 20, 30, 40])
        self.assertEqual(a['x_256'], (12 * 256 + 168) * 256 + 128)
        self.assertEqual((a['direction'], a['speed_raw']), (2, 248))
        self.assertNotIn('collision_eligible', a)

    def test_failure_start_and_end_are_signals_not_causes(self):
        a = ram_at(); b = a.copy(); b[0xe] = 11
        c = b.copy(); c[0xe] = 8
        rows = self.transitions((7792, a), (7793, b), (7794, c))
        self.assertEqual([f for f, _ in events(rows, 'death_signal_started')], [7793])
        self.assertEqual([f for f, _ in events(rows, 'death_signal_ended')], [7794])
        self.assertFalse(any('cause' in e for _, e in events(rows)))

    def test_destination_changes_do_not_create_verified_room_visit(self):
        a = ram_at(**{'750': 101, '751': 16, 'e7': 80, 'e8': 170, 'e9': 70, 'ea': 180})
        b = a.copy(); b[0x750] = 229; b[0x751] = 1
        rows = self.transitions((17496, a), (17497, b))
        self.assertNotEqual(rows[1]['before']['context'], rows[1]['after']['context'])
        self.assertFalse(any('initialization' in e['kind'] or 'visit' in e['kind']
                             for _, e in events(rows)))

    def test_invalid_ram_and_duplicate_observations_rejected(self):
        with self.assertRaises(ValueError):
            report.decode_ram(bytes(2047))
        with self.assertRaises(ValueError):
            self.transitions((10, ram_at()), (10, ram_at()))

    def test_linked_duplicate_keeps_occupancy_separate_from_dispatch(self):
        decoded = report.decode_ram(ram_at(**{'0f': 129, '16': 21}))
        slot = decoded['slots'][0]
        self.assertTrue(slot['occupied_flag'])
        self.assertEqual(slot['dispatch_kind'], 'linked_duplicate')
        self.assertEqual(slot['duplicate_parent_slot_raw'], 1)
        self.assertEqual(decoded['context']['ordinary_occupied_flags'], 1)


class InventoryArchiveTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run = self.root / 'run'
        (self.run / 'candidates').mkdir(parents=True)
        self.movie = b'synthetic original-start movie\n'
        self.manifest = dict(schema_version=2, status='complete',
            source={'commit': 'a' * 40, 'dirty': False},
            hashes_sha256={'movie': sha(self.movie),
                'rom': 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'},
            candidate_sha256={}, outputs_sha256={})
        self.tables = {'episodes.csv': [], 'milestones.csv': [], 'trace.csv': []}
        self.add_episode('baseline', self.movie)

    def add_episode(self, eid, movie):
        ram = ram_at()
        (self.run / 'candidates' / (eid + '.fm2')).write_bytes(movie)
        self.manifest['candidate_sha256'][eid + '.fm2'] = sha(movie)
        self.tables['episodes.csv'].append(dict(episode_id=eid, parent_episode='',
            checkpoint_id='', branch_frame='9', end_frame='11', terminal_ram_hex=ram.hex()))
        self.tables['trace.csv'].append(dict(episode_id=eid, frame='10', ram_hex=ram.hex()))

    def write(self):
        headers = {
            'episodes.csv': ['episode_id', 'parent_episode', 'checkpoint_id', 'branch_frame', 'end_frame', 'terminal_ram_hex'],
            'milestones.csv': ['episode_id', 'milestone_id', 'kind', 'frame', 'ram_hex', 'ram_sha256'],
            'trace.csv': ['episode_id', 'frame', 'ram_hex'],
        }
        for name, rows in self.tables.items():
            with (self.run / name).open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=headers[name], lineterminator='\n')
                writer.writeheader(); writer.writerows(rows)
            self.manifest['outputs_sha256'][name] = sha((self.run / name).read_bytes())
        self.write_manifest()

    def write_manifest(self):
        (self.run / 'run.json').write_text(json.dumps(self.manifest))

    def test_reports_are_deterministic_and_do_not_merge_histories(self):
        self.add_episode('same_ram', b'a distinct complete movie\n')
        self.write()
        rows = report.report_run(self.run)
        self.assertEqual(rows, report.report_run(self.run))
        episodes = [r for r in rows if r['type'] == 'episode']
        self.assertEqual({r['episode_id'] for r in episodes}, {'baseline', 'same_ram'})
        self.assertEqual(len({r['movie_sha256'] for r in episodes}), 2)

    def test_same_complete_movie_remains_separate_episode_lineages(self):
        self.add_episode('same_movie', self.movie)
        self.write()
        rows = report.report_run(self.run)
        episodes = [r for r in rows if r['type'] == 'episode']
        self.assertEqual(len(episodes), 2)
        self.assertEqual(len({r['movie_sha256'] for r in episodes}), 1)
        self.assertEqual({r['episode_id'] for r in rows if r['type'] == 'transition'},
                         {'baseline', 'same_movie'})

    def test_cyclic_episode_ancestry_is_rejected(self):
        self.add_episode('child', self.movie)
        self.tables['episodes.csv'][0]['parent_episode'] = 'child'
        self.tables['episodes.csv'][1]['parent_episode'] = 'baseline'
        self.write()
        with self.assertRaisesRegex(ValueError, 'Cyclic'):
            report.report_run(self.run)

    def test_equal_duplicate_observations_retain_all_sources(self):
        self.tables['trace.csv'].append(self.tables['trace.csv'][0].copy())
        ram = bytes(ram_at())
        self.tables['milestones.csv'].append(dict(episode_id='baseline', milestone_id='fixture',
            kind='diagnostic', frame='10', ram_hex=ram.hex(), ram_sha256=sha(ram)))
        self.write()
        rows = report.report_run(self.run)
        first = next(r for r in rows if r['type'] == 'transition' and r['frame'] == 10)
        self.assertEqual(len(first['observations_after']), 3)

    def test_conflicting_duplicate_is_rejected(self):
        conflicting = self.tables['trace.csv'][0].copy()
        conflicting['ram_hex'] = ram_at(**{'0f': 1}).hex()
        self.tables['trace.csv'].append(conflicting)
        self.write()
        with self.assertRaisesRegex(ValueError, '[Cc]onflict'):
            report.report_run(self.run)

    def test_changed_movie_and_trace_hashes_are_rejected(self):
        self.write()
        movie_path = self.run / 'candidates/baseline.fm2'
        movie_path.write_bytes(self.movie + b'changed')
        with self.assertRaises(ValueError):
            report.report_run(self.run)
        movie_path.write_bytes(self.movie)
        with (self.run / 'trace.csv').open('a') as stream:
            stream.write('\n')
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_unknown_episode_and_out_of_horizon_observation_rejected(self):
        self.tables['trace.csv'][0]['episode_id'] = 'missing'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)
        self.tables['trace.csv'][0]['episode_id'] = 'baseline'
        self.tables['trace.csv'][0]['frame'] = '12'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_missing_candidate_and_unsafe_path_rejected(self):
        self.write()
        del self.manifest['candidate_sha256']['baseline.fm2']
        self.write_manifest()
        with self.assertRaises((ValueError, KeyError)):
            report.report_run(self.run)
        self.manifest['candidate_sha256']['baseline.fm2'] = sha(self.movie)
        self.tables['episodes.csv'][0]['episode_id'] = '../escape'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_cli_will_not_overwrite_existing_output(self):
        self.write()
        output = self.root / 'report.jsonl'
        output.write_text('preserve me\n')
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            report.main([str(self.run), '--out', str(output)])
        self.assertEqual(output.read_text(), 'preserve me\n')


if __name__ == '__main__':
    unittest.main()
