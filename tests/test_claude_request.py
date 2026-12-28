"""What a Claude turn receives: a request that is only text, and reads that stay in the delivered copy."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import runtime  # noqa: E402
from registry import digest  # noqa: E402
import test_squadra  # noqa: E402

REPLY = {'verdict': 'accepted', 'summary': 'Read', 'findings': [], 'coverage': ['code.py'], 'limitations': []}
FAKE = '''#!{python}
import json, pathlib, sys, uuid
if '--version' in sys.argv: print('fake 1'); raise SystemExit(0)
received = sys.stdin.buffer.read()
pathlib.Path({log!r}).write_bytes(received)
if 'exec' in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index('-o') + 1]).write_text(json.dumps({reply!r}))
    print(json.dumps({{'type': 'thread.started', 'thread_id': str(uuid.uuid4())}}))
    print(json.dumps({{'type': 'turn.completed', 'usage': {{}}}}))
else:
    print(json.dumps({{'type': 'result', 'subtype': 'success', 'session_id': str(uuid.uuid4()),
                      'structured_output': {reply!r}, 'result': 'Built'}}))
'''
REQUEST = 'Check @~/notes.txt and "@/tmp/a b.png"; write to team@example.invalid.\n@code.py — perché no?\n'


class ClaudeRequest(unittest.TestCase):
    git, task, ack = (getattr(test_squadra.Workflow, name) for name in ('git', 'task', 'ack'))

    def setUp(self):
        test_squadra.Workflow.setUp(self)
        self.received = self.base / 'received'
        self.client = self.base / 'fake-client'
        self.client.write_text(FAKE.format(python=sys.executable, log=str(self.received), reply=REPLY))
        self.client.chmod(0o700)
        for name, client in (('B', 'claude'), ('RX', 'codex')):
            self.store.append('agent', name, {'id': name, 'role': 'builder' if name == 'B' else 'reviewer',
                              'identity': 'other-' + name, 'client': client, 'repo': str(self.repo), 'skills': [], 'session': ''})

    def turn(self, actor, mode, prompt, task='T', stage='plan'):
        result = runtime.execute(self.store, actor, task, mode=mode, prompt=prompt, stage=stage,
                                 executable=str(self.client), timeout=20)
        self.assertEqual(result['status'], 'passed', result.get('error'))
        run = self.store.resolved()['runs'][result['id']]
        return self.received.read_bytes().decode(), (Path(run['folder']) / 'input.txt').read_text(), run

    def check_escaped(self, sent, kept, run):
        self.assertNotIn('@', sent)
        self.assertTrue(kept.endswith(REQUEST), 'the evidence keeps the request as it was written')
        first, _, body = sent.partition('\n')
        self.assertIn('\\u0040', first)
        self.assertEqual(body, kept.replace('@', '\\u0040'))
        self.assertEqual(run['input_sent'], {'at_sign': '\\u0040', 'first_line': first, 'sha256': digest(sent.encode())})

    def test_a_claude_read_receives_no_at_sign_and_the_registry_says_what_was_sent(self):
        self.ack()
        self.check_escaped(*self.turn('R', 'read', REQUEST))

    def test_a_claude_build_receives_no_at_sign_either(self):
        self.task('BT', owner='B'); self.ack('BT', 'B')
        self.check_escaped(*self.turn('B', 'build', REQUEST, task='BT', stage='code'))

    def test_a_request_without_an_at_sign_is_sent_as_it_is(self):
        self.ack()
        sent, kept, run = self.turn('R', 'read', 'Check code.py: \\u0040 stays. Perché no?\n')
        self.assertEqual(sent, kept)
        self.assertNotIn('input_sent', run)

    def test_codex_receives_the_request_unchanged(self):
        self.ack()
        sent, kept, run = self.turn('RX', 'read', REQUEST)
        self.assertEqual(sent, kept)
        self.assertTrue(sent.endswith(REQUEST))
        self.assertNotIn('input_sent', run)


class ClaudeReadTools(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='squadra-claude-read-'); self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_the_read_tools_work_only_in_the_delivered_copy(self):
        argv = runtime.cli_command('claude', 'read', self.folder)
        self.assertEqual(argv[argv.index('--tools') + 1], 'Read,Glob,Grep')
        self.assertEqual(argv[argv.index('--permission-mode') + 1], 'dontAsk')
        for general in ('--allowedTools', '--allowed-tools', '--add-dir'):
            self.assertNotIn(general, argv)
        self.assertEqual(json.loads(argv[argv.index('--settings') + 1]),
                         {'permissions': {'blockReadsOutsideWorkingDirectories': True}})

    def test_the_sign_in_kept_in_the_user_settings_still_loads(self):
        argv = runtime.cli_command('claude', 'read', self.folder)
        self.assertNotIn('--restricted', argv)
        self.assertEqual(argv[argv.index('--setting-sources') + 1], 'user')

    def test_a_build_keeps_its_own_permissions(self):
        argv = runtime.cli_command('claude', 'build', self.folder)
        self.assertEqual(argv[argv.index('--permission-mode') + 1], 'acceptEdits')
        self.assertNotIn('--settings', argv)


if __name__ == '__main__':
    unittest.main()
