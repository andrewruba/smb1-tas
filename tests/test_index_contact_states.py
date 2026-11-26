"""Synthetic offline fixtures. These tests never import or launch an emulator."""
import contextlib
import csv
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location('index_contact_states',
    Path(__file__).resolve().parents[1]/'scripts/index_contact_states.py')
indexer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(indexer)


class ContactIndexTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run = self.root/'run'
        (self.run/'candidates').mkdir(parents=True)
        self.manifest = dict(schema_version=2, status='complete',
            source={'commit': 'a'*40, 'dirty': False},
            hashes_sha256={'movie': indexer.digest(b'synthetic full movie\n'), 'rom': indexer.ROM_SHA256},
            candidate_sha256={}, outputs_sha256={})
        self.tables = {'episodes.csv': [], 'milestones.csv': [], 'trace.csv': []}
        self.ram = bytearray(2048)
        for address, value in {0x6d: 12, 0x86: 89, 0x400: 112, 0x57: 255,
                               0x700: 1, 0x705: 148, 0x33: 1, 0x45: 1,
                               0xce: 164, 0xb5: 1, 0x9f: 253, 0x433: 32,
                               0x416: 144, 0x709: 40, 0x70a: 144, 0xd: 128,
                               0x71a: 11, 0x71c: 230, 0xe: 5, 0x75f: 7}.items():
            self.ram[address] = value
        self.add_episode('baseline', self.ram)

    def add_episode(self, eid, ram, movie=b'synthetic full movie\n'):
        (self.run/'candidates'/(eid+'.fm2')).write_bytes(movie)
        self.manifest['candidate_sha256'][eid+'.fm2'] = indexer.digest(movie)
        self.tables['episodes.csv'].append(dict(episode_id=eid, parent_episode='',
            checkpoint_id='', branch_frame='9', end_frame='11', terminal_ram_hex=ram.hex()))
        self.tables['trace.csv'].append(dict(episode_id=eid, frame='10', ram_hex=ram.hex()))

    def event(self, eid='baseline', frame='10', ram=None, mid='flag'):
        ram = self.ram if ram is None else ram
        self.tables['milestones.csv'].append(dict(episode_id=eid, milestone_id=mid,
            kind='diagnostic', frame=frame, ram_hex=ram.hex(), ram_sha256=indexer.digest(ram)))

    def write(self):
        headers = {
            'episodes.csv': ['episode_id', 'parent_episode', 'checkpoint_id', 'branch_frame', 'end_frame', 'terminal_ram_hex'],
            'milestones.csv': ['episode_id', 'milestone_id', 'kind', 'frame', 'ram_hex', 'ram_sha256'],
            'trace.csv': ['episode_id', 'frame', 'ram_hex'],
        }
        for name, rows in self.tables.items():
            columns = headers[name] + sorted({key for row in rows for key in row} - set(headers[name]))
            with (self.run/name).open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
                writer.writeheader(); writer.writerows(rows)
            self.manifest['outputs_sha256'][name] = indexer.digest((self.run/name).read_bytes())
        self.write_manifest()

    def write_manifest(self):
        (self.run/'run.json').write_text(json.dumps(self.manifest))

    def test_exact_decoding_and_observation_provenance(self):
        self.event()
        self.write()
        rows = indexer.index_run(self.run)
        self.assertEqual([row['frame'] for row in rows], [10, 11])
        row = rows[0]; state = row['decoded']
        self.assertEqual(state['x_256'], (12*256+89)*256+112)
        self.assertEqual(state['camera_pixels'], 11*256+230)
        self.assertEqual((state['speed_raw'], state['speed'], state['y_speed']), (255, -1, -3))
        self.assertEqual((state['cached_speed'], state['force'], state['moving']), (1, 148, 1))
        self.assertTrue(state['previous_a'])
        self.assertEqual(state['vertical_force'], 40)
        self.assertEqual(state['world'], 7)
        self.assertEqual(row['ram_sha256'], indexer.digest(self.ram))
        self.assertEqual(row['run_json_sha256'], indexer.digest((self.run/'run.json').read_bytes()))
        self.assertEqual(row['movie_sha256'], self.manifest['candidate_sha256']['baseline.fm2'])
        self.assertEqual([obs['kind'] for obs in row['observations']], ['milestone', 'trace'])
        self.assertEqual(row['observations'][0]['milestone_id'], 'flag')
        self.assertEqual(row['observations'][0]['record'], 1)
        self.assertNotIn('terrain', row)
        self.assertNotIn('contact', row)

    def test_identical_observations_merge_but_histories_remain_separate(self):
        self.add_episode('noop', self.ram)
        self.event(); self.event(mid='another_event')
        self.tables['trace.csv'].append(self.tables['trace.csv'][0].copy())
        self.tables['trace.csv'].append(dict(episode_id='baseline', frame='11', ram_hex=self.ram.hex()))
        self.write()
        rows = indexer.index_run(self.run)
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(rows[0]['observations']), 4)
        self.assertEqual({obs['kind'] for obs in rows[1]['observations']}, {'terminal', 'trace'})
        self.assertEqual(rows[0]['movie_sha256'], rows[2]['movie_sha256'])
        self.assertEqual(rows[0]['ram_sha256'], rows[2]['ram_sha256'])
        self.assertNotEqual(rows[0]['episode_id'], rows[2]['episode_id'])

    def test_clock_digits_preserve_raw_bytes_and_invalid_values_are_null(self):
        for digits, expected in [((3, 7, 0), 370), ((0, 0, 0), 0),
                                  ((10, 7, 0), None), ((3, 255, 0), None), ((3, 7, 10), None)]:
            with self.subTest(digits=digits):
                ram = self.ram.copy()
                ram[0x7f8:0x7fb] = bytes(digits)
                ram[0x787] = 23
                decoded = indexer.decode_ram(ram)
                self.assertEqual(tuple(decoded[key] for key in ('clock_hundreds', 'clock_tens', 'clock_ones')), digits)
                self.assertEqual(decoded['displayed_clock'], expected)
                self.assertEqual(decoded['clock_timer'], 23)

    def test_recorded_scores_distinguish_blank_zero_and_absent_columns(self):
        self.event(); self.write()
        observation = indexer.index_run(self.run)[0]['observations'][0]
        self.assertNotIn('recorded_scores', observation)
        self.tables['milestones.csv'][0].update(reference_frames_earlier='0', parent_frames_earlier='', reference_label='Pinned R000')
        self.event(mid='other_reference')
        self.tables['milestones.csv'][1].update(reference_frames_earlier='-21', parent_frames_earlier='0', reference_label='Recorded comparison')
        self.write()
        observations = indexer.index_run(self.run)[0]['observations']
        self.assertEqual(observations[0]['recorded_scores'],
                         dict(reference_frames_earlier='0', parent_frames_earlier='', reference_label='Pinned R000'))
        self.assertEqual(observations[1]['recorded_scores'],
                         dict(reference_frames_earlier='-21', parent_frames_earlier='0', reference_label='Recorded comparison'))

    def test_tied_arrival_preserves_internal_counter_and_all_rng_bytes(self):
        # Equal movie frames and movement can hide different collision parity.
        # Keep the byte itself: parity alone would discard other timer phases.
        first = self.ram.copy(); first[0x09] = 227; first[0x77f] = 18
        first[0x7a7:0x7ae] = bytes([1, 2, 4, 8, 16, 128, 255])
        second = first.copy(); second[0x09] = 236
        self.add_episode('phase227', first, b'phase227 movie')
        self.add_episode('phase236', second, b'phase236 movie')
        self.write()
        rows = {row['episode_id']: row for row in indexer.index_run(self.run) if row['frame'] == 10}
        a, b = rows['phase227'], rows['phase236']
        self.assertEqual(a['frame'], b['frame'])
        self.assertEqual(a['decoded']['x_256'], b['decoded']['x_256'])
        self.assertEqual(a['decoded']['interval'], b['decoded']['interval'])
        self.assertEqual(a['decoded']['rng_bytes'], [1, 2, 4, 8, 16, 128, 255])
        self.assertEqual(a['decoded']['rng_bytes'], b['decoded']['rng_bytes'])
        self.assertEqual([r['decoded']['internal_frame_counter'] for r in (a, b)], [227, 236])
        self.assertNotEqual(a['ram_sha256'], b['ram_sha256'])

    def test_moving_direction_and_early_y160_are_preserved(self):
        moving2 = self.ram.copy(); moving2[0x45] = 2
        early = self.ram.copy(); early[0xce] = 160; early[0xe] = 4
        self.add_episode('moving2', moving2, b'second movie')
        self.add_episode('early_y160', early, b'third movie')
        self.write()
        rows = {row['episode_id']: row for row in indexer.index_run(self.run) if row['frame'] == 10}
        self.assertEqual(len(rows), 3)
        self.assertEqual([rows[e]['decoded']['moving'] for e in ['baseline', 'moving2']], [1, 2])
        self.assertEqual((rows['early_y160']['decoded']['y'], rows['early_y160']['decoded']['engine']), (160, 4))

    def test_csv_corruption_is_rejected_before_indexing(self):
        self.write()
        with (self.run/'trace.csv').open('a') as stream:
            stream.write('\n')
        with self.assertRaisesRegex(ValueError, 'File hash mismatch: trace.csv'):
            indexer.index_run(self.run)

    def test_missing_movie_provenance_and_changed_movie_are_rejected(self):
        self.write()
        original = self.manifest['candidate_sha256'].pop('baseline.fm2')
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'candidate baseline.fm2'):
            indexer.index_run(self.run)
        self.manifest['candidate_sha256']['baseline.fm2'] = original
        self.write_manifest()
        (self.run/'candidates/baseline.fm2').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'File hash mismatch: candidates/baseline.fm2'):
            indexer.index_run(self.run)

    def test_missing_or_wrong_rom_is_rejected_before_decoding(self):
        self.write()
        for value in [None, '0'*64]:
            with self.subTest(rom=value):
                if value is None:
                    self.manifest['hashes_sha256'].pop('rom')
                else:
                    self.manifest['hashes_sha256']['rom'] = value
                self.write_manifest()
                with self.assertRaisesRegex(ValueError, 'verified SMB1 ROM hash'):
                    indexer.index_run(self.run)

    def test_baseline_must_match_recorded_parent_movie(self):
        self.write()
        self.manifest['hashes_sha256']['movie'] = '0'*64
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'Baseline/parent movie hash mismatch'):
            indexer.index_run(self.run)

    def test_conflicting_same_frame_ram_is_rejected_even_with_valid_file_hashes(self):
        other = self.ram.copy(); other[0x45] = 2
        self.event(ram=other)
        self.write()
        with self.assertRaisesRegex(ValueError, 'Conflicting RAM observations: baseline frame 10'):
            indexer.index_run(self.run)

    def test_invalid_ram_event_hash_and_unknown_episode_are_rejected(self):
        self.event(); self.write()
        self.tables['milestones.csv'][0]['ram_sha256'] = '0'*64
        self.write()
        with self.assertRaisesRegex(ValueError, 'Milestone RAM hash mismatch'):
            indexer.index_run(self.run)
        self.tables['milestones.csv'].clear()
        self.tables['trace.csv'][0]['episode_id'] = 'unknown'
        self.write()
        with self.assertRaisesRegex(ValueError, 'Unknown observed episode'):
            indexer.index_run(self.run)
        self.tables['trace.csv'][0].update(episode_id='baseline', ram_hex='00')
        self.write()
        with self.assertRaisesRegex(ValueError, '2048-byte RAM'):
            indexer.index_run(self.run)

    def test_incomplete_manifest_missing_hash_and_out_of_bounds_are_rejected(self):
        self.write(); self.manifest['status'] = 'failed'; self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'complete schema-2'):
            indexer.index_run(self.run)
        self.manifest['status'] = 'complete'
        self.manifest['outputs_sha256'].pop('trace.csv'); self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'SHA256: trace.csv'):
            indexer.index_run(self.run)
        self.tables['trace.csv'][0]['frame'] = '12'; self.write()
        with self.assertRaisesRegex(ValueError, 'outside episode bounds'):
            indexer.index_run(self.run)

    def test_cli_is_deterministic_read_only_by_default_and_out_never_overwrites(self):
        self.write()
        before = {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob('*') if p.is_file()}
        first = io.StringIO()
        with contextlib.redirect_stdout(first):
            indexer.main([str(self.run)])
        second = io.StringIO()
        with contextlib.redirect_stdout(second):
            indexer.main([str(self.run)])
        self.assertEqual(first.getvalue(), second.getvalue())
        self.assertEqual(before, {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob('*') if p.is_file()})
        out = self.root/'index.jsonl'
        indexer.main([str(self.run), '--out', str(out)])
        self.assertEqual(out.read_text(), first.getvalue())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            indexer.main([str(self.run), '--out', str(out)])
        self.assertEqual(out.read_text(), first.getvalue())


if __name__ == '__main__':
    unittest.main()
