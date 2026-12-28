"""Names read from the journal choose a folder or file only inside this registry (synthetic registries only)."""
from pathlib import Path
import shutil
import sys
import unittest
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / 'scripts')]
import test_storage_policy as support
import registry
import storage_policy as policy
from registry import Error, digest, recorded_folder
from registry_projections import ProjectionError, publish

EXPIRE_ALL = {'checkpoints': 0, 'saves': 0, 'hours': 0}
TOUCHED = []
WATCHED = []


def _watch(event, args):
    """Every open and folder listing under a watched path, whoever makes it."""
    if WATCHED and event in {'open', 'os.scandir', 'os.listdir'} and isinstance(args[0], (str, bytes, Path)):
        path = Path(args[0].decode(errors='replace') if isinstance(args[0], bytes) else args[0]).absolute()
        if any(w == path or w in path.parents for w in WATCHED):
            TOUCHED.append((event, str(path)))


sys.addaudithook(_watch)


class RecordedNames(unittest.TestCase):
    git = support.StoragePolicy.git
    task = support.StoragePolicy.task
    proof = support.StoragePolicy.proof
    checkpoint = support.StoragePolicy.checkpoint
    cli = support.StoragePolicy.cli

    def setUp(self):
        support.StoragePolicy.setUp(self)
        self.store.append('ack', 'A', {'message': 'assign-T'})
        self.run_id = self.proof()['id']
        self.start, self.end = (next(e['data'] for e in self.store.events() if e['kind'] == kind)
                                for kind in ('run.start', 'run.end'))
        self.foreign = self.base / 'person' / 'Documents'
        self.foreign.mkdir(parents=True)
        # The bytes of an archived run file: a run folder is purged only when all its files are archived.
        shutil.copyfile(self.root / 'runs' / self.run_id / 'stdout.log', self.foreign / 'thesis.txt')
        self.addCleanup(WATCHED.clear)
        self.addCleanup(TOUCHED.clear)
        self.number = 0

    def delivered(self, sha):
        """A superseded task whose delivery records this candidate name."""
        self.number += 1
        name = 'N' + str(self.number)
        snapshot = registry.snapshot(self.repo)
        self.task(name)
        self.store.append('ack', 'A', {'message': 'assign-' + name})
        self.proof(task=name)
        self.store.append('deliver', 'A', {'task': name, 'snapshot': snapshot, 'frozen': {'sha256': sha}})
        self.task(name + '-next')
        self.store.append('supersede', 'C', {'task': name, 'by': name + '-next', 'reason': 'Synthetic replacement'})

    def ran(self, name):
        """A finished run that records this name and the archived files of a real one."""
        self.store.append('run.start', 'A', {**self.start, 'id': name})
        self.store.append('run.end', 'A', {**self.end, 'id': name})

    def purge(self):
        return policy.purge(self.store, 'C', 'Remove expired synthetic data', apply=True, policy=EXPIRE_ALL)

    def ignored(self, preview):
        return {row['path']: row['reason'] for row in preview['ignored']}

    def refused(self, names):
        """The names are listed with a reason, their folder is untouched, and the rest is still purged."""
        ordinary = self.checkpoint('ordinary')
        before = {str(p): p.lstat() for p in [self.foreign, *self.foreign.rglob('*')]}
        WATCHED.append(self.foreign)
        preview = policy.plan(self.store, policy=EXPIRE_ALL)
        result = self.purge()
        WATCHED.clear()
        self.assertEqual(TOUCHED, [])
        for name in names:
            self.assertIn(name, self.ignored(preview))
            self.assertTrue(self.ignored(preview)[name])
        self.assertNotIn(str(self.foreign), {row['path'] for row in preview['entries']})
        self.assertEqual(before, {str(p): p.lstat() for p in [self.foreign, *self.foreign.rglob('*')]})
        self.assertTrue(self.root.is_dir() and (self.root / 'registry.sqlite3').is_file())
        self.assertIn(str(ordinary), result['removed'])
        self.assertFalse(ordinary.exists())

    def test_candidate_name_must_be_a_digest(self):
        names = [str(self.foreign), '../../person/Documents', '..', '', 'A' * 64]
        for name in names:
            self.delivered(name)
        (self.root / 'candidates').mkdir(exist_ok=True)
        self.refused(names)

    def test_run_name_must_be_a_folder_name(self):
        names = [str(self.foreign), '../../person/Documents', '..', '.', '']
        for name in names:
            self.ran(name)
        self.refused(names)

    def test_linked_candidate_and_run_are_ignored(self):
        sha = digest(b'linked candidate')
        self.delivered(sha)
        self.ran('linked-run')
        (self.root / 'candidates').mkdir(exist_ok=True)
        (self.root / 'candidates' / sha).symlink_to(self.foreign)
        (self.root / 'runs' / 'linked-run').symlink_to(self.foreign)
        self.refused([sha, 'linked-run'])

    def test_linked_storage_folder_is_ignored(self):
        sha = digest(b'inside a linked folder')
        self.delivered(sha)
        (self.foreign / sha).mkdir()
        shutil.rmtree(self.root / 'candidates', ignore_errors=True)
        (self.root / 'candidates').symlink_to(self.foreign)
        preview = policy.plan(self.store, policy=EXPIRE_ALL)
        self.assertIn('symlink', self.ignored(preview)[sha])
        self.assertTrue((self.foreign / sha).is_dir())

    def test_quarantine_outside_this_registry_is_listed_as_ignored(self):
        sha = digest(b'repaired candidate')
        self.delivered(sha)
        outside = self.foreign / ('damaged-' + sha)
        outside.mkdir()
        self.store.append('output', 'C', {'task': 'N1', 'text': 'Repair', 'next': 'Read', 'artifacts': [],
                          'candidate_action': {'action': 'repair', 'sha256': sha, 'reason': 'Synthetic repair',
                                               'quarantine': str(outside)}})
        self.refused([str(outside)])

    def test_a_refused_name_of_an_open_task_does_not_protect_everything(self):
        self.task('open')
        self.store.append('ack', 'A', {'message': 'assign-open'})
        self.proof(task='open')
        # The temporary folder of this test holds the registry, the checkpoint and the person's files.
        name = str(self.base)
        self.store.append('deliver', 'A', {'task': 'open', 'snapshot': registry.snapshot(self.repo), 'frozen': {'sha256': name}})
        self.refused([name])

    def test_ordinary_run_is_still_purged(self):
        folder = self.root / 'runs' / self.run_id
        self.assertTrue(folder.is_dir())
        self.assertIn(str(folder), self.purge()['removed'])
        self.assertFalse(folder.exists())

    def test_purge_judges_each_entry_again_before_removing_it(self):
        original = policy.plan
        for kind, extra in (('candidate', {'sha256': digest(b'x'), 'task': 'T'}), ('run', {}), ('quarantine', {}),
                            ('checkpoint', {}), ('save', {})):
            with self.subTest(kind):
                self.foreign.mkdir(exist_ok=True)
                (self.foreign / 'thesis.txt').write_text('Written by the person')

                def planned(*args, **kwargs):
                    result = original(*args, **kwargs)
                    result['entries'].append({'path': str(self.foreign), 'kind': kind, 'eligible': True, 'protected': [],
                                              **policy.tree_facts(self.foreign), **extra})
                    return result
                ordinary = self.checkpoint('ordinary-' + kind)
                with patch.object(policy, 'plan', planned):
                    result = self.purge()
                self.assertTrue((self.foreign / 'thesis.txt').is_file())
                self.assertIn(str(self.foreign), {row['path'] for row in result['kept']})
                self.assertIn(str(ordinary), result['removed'])

    def test_run_folder_replaced_by_a_link_during_purge_is_kept(self):
        folder = self.root / 'runs' / self.run_id
        original = policy.record

        def swap(store, actor, action, **data):
            result = original(store, actor, action, **data)
            if action == 'purge' and data['phase'] == 'started':
                shutil.rmtree(folder)
                folder.symlink_to(self.foreign)
            return result

        ordinary = self.checkpoint('ordinary')
        with patch.object(policy, 'record', swap):
            result = self.purge()
        self.assertTrue((self.foreign / 'thesis.txt').is_file())
        self.assertEqual([row['path'] for row in result['kept']], [str(folder)])
        self.assertIn(str(ordinary), result['removed'])

    def test_one_rule_for_every_recorded_folder(self):
        self.assertEqual(recorded_folder(self.root, 'runs', 'plain'), self.root / 'runs' / 'plain')
        for name in ('', '.', '..', '/', '/tmp', 'a/b', 'a/', '../a', None, 7, ['a']):
            with self.subTest(name), self.assertRaises(Error):
                recorded_folder(self.root, 'runs', name)
        with self.assertRaises(Error):
            registry._run_files(self.store, {'id': '..'})


class RecordedDays(unittest.TestCase):
    setUp = support.StoragePolicy.setUp
    git = support.StoragePolicy.git
    task = support.StoragePolicy.task
    cli = support.StoragePolicy.cli

    def test_export_judges_the_day_before_it_replaces_any_file(self):
        person = self.base / 'person'
        person.mkdir()
        (person / 'NOTES.md').write_text('Written by the person')
        self.assertEqual(self.cli('export')[0], 0)
        with patch.object(registry, 'now', return_value='/NOTES'):
            self.store.append('message', 'C', {'id': 'dated', 'to': 'A', 'body': 'Synthetic', 'info': True})
        (self.root / 'posta' / 'exchange-').symlink_to(person)
        exported = {p: p.read_bytes() for p in self.root.rglob('*')
                    if p.is_file() and p.suffix in {'.md', '.jsonl', '.json'}}
        self.assertGreater(len(exported), 3)
        code, _, err = self.cli('export')
        self.assertNotEqual(code, 0)
        self.assertIn('Invalid event day', err)
        self.assertEqual((person / 'NOTES.md').read_text(), 'Written by the person')
        self.assertEqual([p.name for p in person.iterdir()], ['NOTES.md'])
        self.assertEqual(exported, {p: p.read_bytes() for p in exported})

    def test_incremental_views_judge_the_day_before_they_are_rebuilt(self):
        self.assertEqual(self.cli('export')[0], 0)
        with patch.object(registry, 'now', return_value='/NOTES'):
            self.store.append('message', 'C', {'id': 'dated', 'to': 'A', 'body': 'Synthetic', 'info': True})
        views = {name: (self.root / name).read_bytes() for name in ('events.jsonl', 'squadra-posta.md')}
        with self.assertRaisesRegex(ProjectionError, 'Invalid event day'):
            publish(self.store)
        self.assertEqual(views, {name: (self.root / name).read_bytes() for name in views})


if __name__ == '__main__':
    unittest.main()
