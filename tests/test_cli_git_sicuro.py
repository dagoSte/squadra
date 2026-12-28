"""Git reads projects that may be someone else's: no program named by the project starts, and ordinary projects read as before."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import registry


class ProjectPrograms(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.mark = self.base / 'started'
        self.time = 1
        home = self.base / 'home'
        home.mkdir()
        self.person = home / '.gitconfig'
        self.person.write_text('[user]\n\tname = Demo\n\temail = demo@example.invalid\n', encoding='utf-8')
        clean = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        patch = mock.patch.dict(os.environ, {**clean, 'HOME': str(home), 'XDG_CONFIG_HOME': str(home),
                                             'GIT_CONFIG_NOSYSTEM': '1'}, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        self.reads = self.program('reads.sh', 'exec /bin/cat')
        self.ends = self.program('ends.sh', 'exit 1')
        self.repo = self.project(self.base / 'project')

    def program(self, name, end):
        path = self.base / name
        path.write_text(f"#!/bin/sh\n/usr/bin/touch '{self.mark}'\n{end}\n", encoding='utf-8')
        path.chmod(0o700)
        return str(path)

    def plain(self, repo, *args, data=None):
        """Git as the person runs it, to prepare the example."""
        done = subprocess.run(['git', *args], cwd=repo, input=data, capture_output=True, check=True)
        return done.stdout.decode().strip()

    def project(self, path):
        path.mkdir()
        self.plain(path, 'init', '-q', '-b', 'main')
        (path / 'a.txt').write_text('one\n', encoding='utf-8')
        (path / '.gitattributes').write_text('*.txt filter=x diff=x\n', encoding='utf-8')
        self.plain(path, 'add', '.')
        self.plain(path, 'commit', '-qm', 'files')
        return path

    def touched(self, path):
        """Git trusts a file whose size and time did not change: a new time makes it read the file again."""
        self.time += 1
        os.utime(path, (self.time, self.time))

    def inner(self, name='inner'):
        path = self.project(self.repo / name)
        subprocess.run(['git', 'add', name], cwd=self.repo, capture_output=True, check=True)
        self.plain(self.repo, 'commit', '-qm', 'inner')
        self.touched(path / 'a.txt')
        return path

    def missing(self, repo, url):
        for key, value in (('core.repositoryFormatVersion', '1'), ('extensions.partialClone', 'far'),
                           ('remote.far.promisor', 'true'), ('remote.far.url', url)):
            self.plain(repo, 'config', key, value)
        name = self.plain(repo, 'rev-parse', 'HEAD^{tree}')
        (repo / '.git/objects' / name[:2] / name[2:]).unlink()

    def signed(self, repo):
        commit = self.plain(repo, 'cat-file', 'commit', 'HEAD') + '\n'
        head, message = commit.split('\n\n', 1)
        body = (head + '\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n fake\n -----END PGP SIGNATURE-----\n\n' + message)
        name = self.plain(repo, 'hash-object', '-t', 'commit', '-w', '--stdin', data=body.encode())
        self.plain(repo, 'update-ref', 'HEAD', name)

    COMMANDS = (('status', '--porcelain', '--untracked-files=all'), ('diff', '--binary', 'HEAD', '--'),
                ('diff', '--name-only', '-z'), ('describe', '--always', '--dirty'), ('show', 'HEAD'), ('log', '-1', '-p'),
                ('checkout', '--detach', 'HEAD'), ('add', '--dry-run', '-A'), ('stash', 'list'), ('rev-parse', 'HEAD'),
                ('ls-files', '--stage', '-z'), ('archive', '--format=tar', 'HEAD'))

    def started(self, commands=COMMANDS, **options):
        found = []
        for command in commands:
            self.mark.unlink(missing_ok=True)
            for path in self.repo.rglob('a.txt'):
                self.touched(path)
            registry.git_process(self.repo, *command, **options)
            if self.mark.exists():
                found.append(' '.join(command[:2]))
        return found

    def test_the_example_really_starts_programs_with_plain_git(self):
        self.plain(self.inner(), 'config', 'filter.x.clean', self.reads)
        self.plain(self.repo, 'status', '--porcelain')
        self.assertTrue(self.mark.exists())

    def test_filter_of_a_project_inside(self):
        self.plain(self.inner(), 'config', 'filter.x.clean', self.reads)
        self.assertEqual(self.started(), [])

    def test_filter_of_a_project_two_levels_inside_and_from_a_folder_below(self):
        inner = self.inner()
        deep = self.project(inner / 'deep')
        subprocess.run(['git', 'add', 'deep'], cwd=inner, capture_output=True, check=True)
        self.plain(inner, 'commit', '-qm', 'deep')
        self.plain(self.repo, 'commit', '-qam', 'deep')
        self.plain(deep, 'config', 'filter.x.process', self.reads)
        self.touched(deep / 'a.txt')
        self.assertEqual(self.started(), [])
        (self.repo / 'below').mkdir()
        self.mark.unlink(missing_ok=True)
        registry.git_process(None, '-C', str(self.repo / 'below'), 'status', '--porcelain')
        self.assertFalse(self.mark.exists())

    def test_filter_of_a_project_inside_written_in_an_included_file_or_for_one_checkout(self):
        inner = self.inner()
        (inner / '.git/more').write_text(f'[filter "x"]\n\tclean = {self.reads}\n', encoding='utf-8')
        self.plain(inner, 'config', 'include.path', 'more')
        self.assertEqual(self.started(), [])
        self.plain(inner, 'config', '--unset', 'include.path')
        self.plain(inner, 'config', 'extensions.worktreeConfig', 'true')
        self.plain(inner, 'config', '--worktree', 'filter.x.clean', self.reads)
        self.assertEqual(self.started(), [])

    def test_monitor_hooks_and_comparison_programs_of_a_project_inside(self):
        inner = self.inner()
        for key in ('core.fsmonitor', 'diff.external', 'diff.x.command', 'diff.x.textconv'):
            self.plain(inner, 'config', key, self.reads)
        hook = inner / '.git/hooks/post-index-change'
        hook.parent.mkdir(exist_ok=True)
        hook.write_bytes(Path(self.reads).read_bytes())
        hook.chmod(0o700)
        # With this setting of the outer project Git compares the inner files with a command of its own.
        self.plain(self.repo, 'config', 'diff.submodule', 'diff')
        self.assertEqual(self.started(), [])
        (inner / 'a.txt').write_text('two\n', encoding='utf-8')
        self.assertEqual(self.started(), [])

    def test_missing_object_with_a_program_as_address(self):
        self.missing(self.repo, 'ext::' + self.ends)
        self.plain(self.repo, 'config', 'protocol.ext.allow', 'always')
        self.assertEqual(self.started(), [])

    def test_missing_object_with_an_ssh_command(self):
        self.missing(self.repo, 'ssh://far.invalid/p')
        self.plain(self.repo, 'config', 'core.sshCommand', self.ends)
        self.assertEqual(self.started(), [])

    def test_missing_object_in_a_project_inside(self):
        inner = self.inner()
        self.missing(inner, 'ssh://far.invalid/p')
        self.plain(inner, 'config', 'core.sshCommand', self.ends)
        self.assertEqual(self.started(), [])

    def test_signature_program_while_reading_history(self):
        self.signed(self.repo)
        self.plain(self.repo, 'config', 'log.showSignature', 'true')
        self.plain(self.repo, 'config', 'gpg.program', self.ends)
        self.assertEqual(self.started((('log', '-1', '--format=%s'), ('log', '-1'), ('show', 'HEAD'), ('stash', 'list'))), [])

    def test_command_listing_the_objects_of_another_folder(self):
        far, other = self.project(self.base / 'far'), self.project(self.base / 'other')
        (self.repo / '.git/objects/info').mkdir(exist_ok=True)
        (self.repo / '.git/objects/info/alternates').write_text(f'{far}/.git/objects\n', encoding='utf-8')
        self.plain(self.repo, 'config', 'core.alternateRefsCommand', self.ends)
        self.plain(other, 'commit', '-q', '--allow-empty', '-m', 'next')
        self.assertEqual(self.started((('fetch', '--no-tags', str(other), 'main'),), local_only=True), [])
        self.assertTrue((self.repo / '.git/FETCH_HEAD').read_text(encoding='utf-8'), 'the fetch itself still works')
        self.assertEqual(self.started((('clone', '-q', '--no-hardlinks', str(self.repo), str(self.base / 'copy')),)), [])
        self.assertTrue((self.base / 'copy/a.txt').is_file())

    def test_links_that_lead_back_to_the_project_end(self):
        """Two of them: followed one by one, the folders would double at every step."""
        for name in ('inner', 'other'):
            inner = self.inner(name)
            inner.rename(self.base / name)
            inner.symlink_to(self.repo)
        plain = subprocess.run(['git', 'status', '--porcelain'], cwd=self.repo, capture_output=True)
        done = registry.git_process(self.repo, 'status', '--porcelain', timeout=20)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (plain.returncode, plain.stdout, plain.stderr))

    def test_each_reading_closes_the_addresses_also_for_an_older_git(self):
        """Either variable is enough here; before 2.44 Git only knows the second one."""
        with mock.patch.object(registry.subprocess, 'run', wraps=subprocess.run) as run:
            registry.git_process(self.repo, 'status', '--porcelain')
        for call in run.call_args_list:
            env = call.kwargs['env']
            self.assertEqual((env['GIT_NO_LAZY_FETCH'], env['GIT_ALLOW_PROTOCOL']), ('1', ''))

    def test_ordinary_answers_do_not_change(self):
        read = lambda *args: registry.git_process(self.repo, *args)
        self.assertEqual(read('status', '--porcelain').stdout, b'')
        inner = self.inner()
        self.assertEqual(read('status', '--porcelain').stdout, b'')
        (inner / 'a.txt').write_text('two\n', encoding='utf-8')
        self.assertEqual(read('status', '--porcelain').stdout, b' M inner\n')
        self.assertIn(b'-dirty', read('diff', 'HEAD').stdout)
        # A folder outside any project: the comparison of two files needs none.
        outside = self.base / 'outside'
        outside.mkdir()
        for name in ('one', 'two'):
            (outside / name).write_text(name + '\n', encoding='utf-8')
        done = registry.git_process(outside, 'diff', '--no-index', '--numstat', 'one', 'two')
        self.assertEqual((done.returncode, done.stderr), (1, b''))

    def test_the_persons_own_filter_and_ssh_are_no_reason_to_stop(self):
        with self.person.open('a', encoding='utf-8') as file:
            file.write('[filter "x"]\n\tclean = /bin/cat\n\tsmudge = /bin/cat\n\trequired = true\n[core]\n\tsshCommand = ssh -i other\n')
        self.plain(self.repo, 'config', 'remote.origin.url', 'git@far.invalid:p.git')
        self.touched(self.repo / 'a.txt')
        done = registry.git_process(self.repo, 'status', '--porcelain')
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, b'', b''))

    def test_commands_that_read_no_files_cost_nothing_more(self):
        """Two processes as before: the reading of the filters and the command itself."""
        with mock.patch.object(registry.subprocess, 'run', wraps=subprocess.run) as run:
            registry.git_process(self.repo, 'rev-parse', 'HEAD')
            self.assertEqual(run.call_count, 2)
            run.reset_mock()
            registry.git_process(self.repo, 'status', '--porcelain')
            self.assertLessEqual(run.call_count, 3)


if __name__ == '__main__':
    unittest.main()
