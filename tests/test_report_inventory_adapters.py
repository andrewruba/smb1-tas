"""Synthetic context/provenance acceptance cases; no archive replay or emulator."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('inventory_report_adapters',
    ROOT / 'scripts/report_inventory_events.py')
report = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(report)
ROM_SHA = 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ram(engine=8):
    data = bytearray(2048)
    data[0xe], data[0x770], data[0x772] = engine, 1, 3
    return bytes(data)


class AdapterFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run = self.root / 'run'
        self.run.mkdir()

    def json_file(self, path, data):
        path.write_text(json.dumps(data, sort_keys=True) + '\n')
        return sha(path.read_bytes())

    def csv_file(self, name, fields, rows):
        path = self.run / name
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        return sha(path.read_bytes())


class V3ContextAdapterTests(AdapterFixture):
    def setUp(self):
        super().setUp()
        (self.run / 'candidates').mkdir()
        movie = b'version 3\n' + b'|0|........|........||\n' * 4293
        (self.run / 'candidates/baseline.fm2').write_bytes(movie)
        self.manifest = dict(status='complete', schema_version=3,
            source={'commit': 'b' * 40, 'dirty': False},
            hashes_sha256={'movie': sha(movie), 'rom': ROM_SHA},
            candidate_sha256={'baseline.fm2': sha(movie)}, outputs_sha256={},
            config={'event_context': {'before_frames': 1, 'after_frames': 1,
                'first_failure': True, 'milestones': ['late'], 'max_snapshots': 4}},
            counters={'context_events': 2, 'context_snapshots': 3})
        self.episodes = [dict(episode_id='baseline', parent_episode='', checkpoint_id='',
            branch_frame='4290', end_frame='4293', first_failure_frame='4292',
            first_failure_engine='11', history_branch_failure_frame='',
            history_terminal_failure_frame='4292', terminal_ram_hex=ram(11).hex())]
        self.trace = [dict(episode_id='baseline', frame='4291', ram_hex=ram().hex())]
        self.milestones = [dict(episode_id='baseline', milestone_id='late', kind='diagnostic',
            frame='4293', ram_hex=ram(11).hex(), ram_sha256=sha(ram(11)))]
        self.context = [dict(episode_id='baseline', frame=str(frame), command='0', p1='0', p2='0',
            ram_hex=ram(8 if frame == 4291 else 11).hex()) for frame in range(4291, 4294)]
        self.links = [
            dict(episode_id='baseline', event_kind='first_failure', event_id='first_failure',
                frame='4292', start_frame='4291', end_frame='4293',
                history_first_failure_frame='4292', failure_phase='at_first_observed_failure'),
            dict(episode_id='baseline', event_kind='milestone', event_id='late',
                frame='4293', start_frame='4292', end_frame='4293',
                history_first_failure_frame='4292', failure_phase='after_first_observed_failure'),
        ]

    def write(self):
        tables = [
            ('episodes.csv', list(self.episodes[0]), self.episodes),
            ('trace.csv', ['episode_id', 'frame', 'ram_hex'], self.trace),
            ('milestones.csv', ['episode_id', 'milestone_id', 'kind', 'frame', 'ram_hex', 'ram_sha256'], self.milestones),
            ('context.csv', ['episode_id', 'frame', 'command', 'p1', 'p2', 'ram_hex'], self.context),
            ('context-events.csv', ['episode_id', 'event_kind', 'event_id', 'frame', 'start_frame', 'end_frame',
                'history_first_failure_frame', 'failure_phase'], self.links),
        ]
        for name, fields, rows in tables:
            self.manifest['outputs_sha256'][name] = self.csv_file(name, fields, rows)
        self.json_file(self.run / 'run.json', self.manifest)

    def test_context_conflicting_with_trace_rejected_after_valid_hashes(self):
        self.context[0]['ram_hex'] = ram(11).hex()
        self.write()
        with self.assertRaisesRegex(ValueError, '[Cc]onflict'):
            report.report_run(self.run)

    def test_failure_phase_uses_each_snapshot_not_referenced_event(self):
        self.write()
        rows = report.report_run(self.run)
        target = next(r for r in rows if r['type'] == 'transition' and r['frame'] == 4292)
        self.assertEqual(target['previous_frame'], 4291)
        self.assertEqual(target['before_failure_phase'], 'before_first_observed_failure')
        self.assertEqual(target['after_failure_phase'], 'at_first_observed_failure')
        later = next(r for r in rows if r['type'] == 'transition' and r['frame'] == 4293)
        self.assertEqual(later['after_failure_phase'], 'after_first_observed_failure')

    def test_observed_failure_cannot_precede_recorded_first_failure(self):
        self.trace[0]['ram_hex'] = ram(11).hex()
        self.context[0]['ram_hex'] = ram(11).hex()
        self.write()
        with self.assertRaisesRegex(ValueError, 'Observed failure contradicts recorded history'):
            report.report_run(self.run)

    def test_overlapping_distinct_context_references_are_preserved(self):
        self.write()
        rows = report.report_run(self.run)
        target = next(r for r in rows if r['type'] == 'transition' and r['frame'] == 4292)
        context = next(ref for ref in target['observations_after'] if ref['kind'] == 'context')
        self.assertEqual({(r['event_kind'], r['event_id'], r['frame']) for r in context['context_events']},
                         {('first_failure', 'first_failure', 4292), ('milestone', 'late', 4293)})

    def test_inherited_failure_history_labels_pre_event_snapshot_after_failure(self):
        self.episodes[0]['history_branch_failure_frame'] = '4280'
        self.episodes[0]['history_terminal_failure_frame'] = '4280'
        for link in self.links:
            link['history_first_failure_frame'] = '4280'
            link['failure_phase'] = 'after_first_observed_failure'
        self.write()
        rows = report.report_run(self.run)
        target = next(r for r in rows if r['type'] == 'transition' and r['frame'] == 4292)
        self.assertEqual(target['before_failure_phase'], 'after_first_observed_failure')
        self.assertEqual(target['after_failure_phase'], 'after_first_observed_failure')

    def test_reference_failure_phase_conflicting_with_history_rejected(self):
        self.links[0]['failure_phase'] = 'after_first_observed_failure'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_duplicate_context_record_rejected(self):
        self.context.append(self.context[0].copy())
        self.manifest['counters']['context_snapshots'] = len(self.context)
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_context_input_disagrees_with_candidate_movie(self):
        self.context[0]['p1'] = '128'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_context_after_movie_tail_uses_neutral_input(self):
        path = self.run / 'candidates/baseline.fm2'
        movie = b'version 3\n' + b'|0|........|........||\n' * 4291
        path.write_bytes(movie)
        self.manifest['hashes_sha256']['movie'] = sha(movie)
        self.manifest['candidate_sha256']['baseline.fm2'] = sha(movie)
        self.write()
        rows = report.report_run(self.run)
        self.assertTrue(any(r['type'] == 'transition' and r['frame'] == 4293 for r in rows))
        self.context[-1]['p1'] = '1'
        self.write()
        with self.assertRaisesRegex(ValueError, 'input/movie mismatch'):
            report.report_run(self.run)

    def test_missing_required_context_snapshot_rejected(self):
        self.context.pop(0)
        self.manifest['counters']['context_snapshots'] = len(self.context)
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_missing_context_file_rejected(self):
        self.write()
        (self.run / 'context.csv').unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            report.report_run(self.run)

    def test_malformed_ram_context_rejected_even_with_updated_file_hash(self):
        self.context[0]['ram_hex'] = bytes(2047).hex()
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_unknown_episode_in_context_rejected(self):
        self.context[0]['episode_id'] = 'not_this_episode'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_context_reference_to_absent_snapshot_rejected(self):
        self.links[0]['start_frame'] = '4290'
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)


class FceuxProvenanceAdapterTests(AdapterFixture):
    def setUp(self):
        super().setUp()
        self.movie = b'synthetic original-start FCEUX movie\n'
        (self.run / 'movie.fm2').write_bytes(self.movie)
        self.start = dict(original_start=True,
            source={'commit': 'c' * 40, 'dirty': False},
            hashes_sha256={'movie': sha(self.movie), 'rom': ROM_SHA},
            bounds={'frames_each': 11, 'trace_windows': [[10, 11]], 'snapshots_each': 2})
        self.complete = dict(actual_completed_frames=11, end_counter=11,
            trace_rows=2, before_callbacks=11, bootstrap_after_callbacks=0,
            yield_calls=12, sequence_rows=22)
        self.manifest = dict(status='complete', actual_completed_frames_verified=True,
            actual_completed_frames=11, end_counter=11, trace_rows=2,
            sequence_rows=22, exit_code=0, terminal_ram_sha256=sha(ram()), outputs_sha256={})

    def write(self):
        self.manifest['outputs_sha256']['trace.csv'] = self.csv_file('trace.csv',
            ['frame', 'owner', 'ram_hex'], [dict(frame=str(f), owner=str(f), ram_hex=ram().hex()) for f in (10, 11)])
        sequence = []
        for frame in range(1, 12):
            for kind, counter in [('before', frame-1), ('after', frame)]:
                sequence.append(dict(sequence=str(len(sequence)+1), kind=kind,
                    emulator_counter=str(counter), owner=str(frame), yield_call=str(frame)))
        self.manifest['outputs_sha256']['sequence.csv'] = self.csv_file('sequence.csv',
            ['sequence', 'kind', 'emulator_counter', 'owner', 'yield_call'], sequence)
        self.manifest['start_sha256'] = self.json_file(self.run / 'start.json', self.start)
        self.manifest['outputs_sha256']['start.json'] = self.manifest['start_sha256']
        self.manifest['outputs_sha256']['complete.json'] = self.json_file(self.run / 'complete.json', self.complete)
        self.manifest['outputs_sha256']['movie.fm2'] = sha((self.run / 'movie.fm2').read_bytes())
        self.json_file(self.run / 'run.json', self.manifest)

    def test_valid_completed_frame_archive_keeps_owner_as_provenance(self):
        self.write()
        rows = report.report_run(self.run)
        episodes = [r for r in rows if r['type'] == 'episode']
        self.assertEqual(len(episodes), 1)
        self.assertEqual(episodes[0]['observed_snapshots'], 2)
        self.assertEqual((episodes[0]['first_observed_frame'], episodes[0]['last_observed_frame']), (10, 11))

    def test_run_start_hash_mismatch_rejected(self):
        self.write()
        self.manifest['start_sha256'] = '0' * 64
        self.json_file(self.run / 'run.json', self.manifest)
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_movie_changed_and_outer_hash_updated_still_fails_start_chain(self):
        (self.run / 'movie.fm2').write_bytes(self.movie + b'changed\n')
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_bad_rom_identity_in_rehashed_start_rejected(self):
        self.start['hashes_sha256']['rom'] = '0' * 64
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)

    def test_completed_frame_marker_disagreement_rejected(self):
        self.complete['actual_completed_frames'] = 10
        self.write()
        with self.assertRaises(ValueError):
            report.report_run(self.run)


class NativeObservationAdapterTests(AdapterFixture):
    def setUp(self):
        super().setUp()
        self.parent_path = 'movies/reference/synthetic.fm2'
        self.parent = self.root / self.parent_path
        self.parent.parent.mkdir(parents=True)
        self.parent.write_bytes(b'version 3\n' + b'|0|........|........||\n' * 11)
        self.definition_path = self.root / 'experiments/E043-screen-edge-ending/definition.json'
        self.definition_path.parent.mkdir(parents=True)
        self.definition = dict(id='E043', files_sha256={self.parent_path: sha(self.parent.read_bytes()),
            'roms/Super Mario Bros. (Japan, USA).nes': ROM_SHA})
        self.manifest = dict(status='complete',
            source={'commit': 'd' * 40, 'dirty': False}, parent='synthetic',
            parent_path=self.parent_path, parent_sha256=sha(self.parent.read_bytes()),
            unchanged_original_inputs=True, branch_frame=10, terminal_frame=11,
            trace_rows=2, outputs_sha256={})

    def write(self):
        self.manifest['outputs_sha256']['ram.csv'] = self.csv_file('ram.csv',
            ['frame', 'ram_hex'], [dict(frame=str(f), ram_hex=ram().hex()) for f in (10, 11)])
        self.manifest['definition_sha256'] = self.json_file(self.definition_path, self.definition)
        self.json_file(self.run / 'observation.json', self.manifest)

    def load(self):
        with patch.object(report, 'ROOT', self.root):
            return report.report_run(self.run)

    def test_pinned_parent_and_definition_are_accepted(self):
        self.write()
        rows = self.load()
        self.assertEqual(rows[0]['adapter'], 'native_observation')
        episode = next(r for r in rows if r['type'] == 'episode')
        self.assertEqual(episode['movie_sha256'], sha(self.parent.read_bytes()))
        self.assertEqual(episode['observed_snapshots'], 2)

    def test_changed_parent_movie_rejected(self):
        self.write()
        self.parent.write_bytes(self.parent.read_bytes() + b'changed\n')
        with self.assertRaises(ValueError):
            self.load()

    def test_changed_definition_rejected(self):
        self.write()
        self.definition_path.write_text(self.definition_path.read_text() + '\n')
        with self.assertRaises(ValueError):
            self.load()

    def test_wrong_rom_pin_in_rehashed_definition_rejected(self):
        self.definition['files_sha256']['roms/Super Mario Bros. (Japan, USA).nes'] = '0' * 64
        self.write()
        with self.assertRaises(ValueError):
            self.load()

    def test_parent_pin_conflict_in_rehashed_definition_rejected(self):
        self.definition['files_sha256'][self.parent_path] = '0' * 64
        self.write()
        with self.assertRaises(ValueError):
            self.load()


if __name__ == '__main__':
    unittest.main()
