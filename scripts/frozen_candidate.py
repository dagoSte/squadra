"""Materialize a proved candidate without retaining the builder's working tree."""
from contextlib import contextmanager
import hashlib
import os
import stat
import uuid
from pathlib import Path
import shutil
import tempfile

from registry import (ARTIFACT_DIGEST, Error, canonical, digest, git, git_probe, git_process, git_blob_id,
                      git_blobs, git_object_format, plain, recorded_folder, require, snapshot)
from storage_reuse import ReuseError, dedupe_tree, place, reuse_index


def candidate_folder(root, sha):
    require(root is not None and isinstance(sha, str) and ARTIFACT_DIGEST.fullmatch(sha), 'Invalid frozen candidate address')
    return recorded_folder(Path(root).resolve(), 'candidates', sha)


def repository(task, root):
    path = candidate_folder(root, task['delivery']['frozen'].get('sha256')) / 'repo'
    require(path.resolve().is_relative_to(Path(root).resolve() / 'candidates'),
            'Frozen candidate must remain inside this registry')
    return path


def measured(task, path):
    measured = snapshot(path)
    measured['repo'] = task['repo']
    measured['sha256'] = digest(canonical({k: measured[k] for k in ('repo', 'head', 'files')}).encode())
    return measured


MAX_COPY_BYTES = 512 * 1024 * 1024
MAX_TOTAL_BYTES = 2 * 1024 * 1024 * 1024
QUOTA_HELP = ('; inspect with candidate status; coordinator: candidate retire --actor COORD --sha256 SHA --reason TEXT '
              'for an obsolete copy, or candidate limits --actor COORD --max-copy-mib N --max-total-mib N --reason TEXT')


def limits(store):
    try:
        value = next((o['candidate_action'] for o in reversed(store.view()['outputs'])
                      if o.get('candidate_action', {}).get('action') == 'limits'), {})
        return value.get('max_copy_bytes', MAX_COPY_BYTES), value.get('max_total_bytes', MAX_TOTAL_BYTES)
    finally:
        store.release_views()


def size(path):
    """Allocated-byte upper bound: each hardlinked inode once; COW extents may overlap."""
    seen, total = set(), 0
    for p in Path(path).rglob('*'):
        info = p.lstat()
        key = info.st_dev, info.st_ino
        if stat.S_ISREG(info.st_mode) and key not in seen:
            seen.add(key)
            total += info.st_blocks * 512
    return total


@contextmanager
def cache_lock(store):
    import fcntl
    folder = store.root / 'candidates'
    folder.mkdir(mode=0o700, exist_ok=True)
    require(not folder.is_symlink(), 'Candidate folder cannot be a symlink')
    fd = os.open(folder / '.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode) and os.fstat(fd).st_nlink == 1, 'Unsafe candidate lock')
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def readonly(path):
    for parent, dirs, files in os.walk(path, topdown=False, followlinks=False):
        for name in files:
            leaf = Path(parent) / name
            if not leaf.is_symlink():
                info = leaf.stat()
                mode = 0o555 if info.st_mode & 0o111 else 0o444
                if stat.S_IMODE(info.st_mode) != mode:
                    require(info.st_nlink == 1, 'Cannot change mode of a shared frozen file')
                    leaf.chmod(mode)
        for name in dirs:
            leaf = Path(parent) / name
            if not leaf.is_symlink():
                leaf.chmod(0o555)
    Path(path).chmod(0o555)


def remove(path):
    def retry(function, name, _):
        Path(name).parent.chmod(0o700)
        if Path(name).is_dir() and not Path(name).is_symlink():
            Path(name).chmod(0o700)
        function(name)
    shutil.rmtree(path, onerror=retry)


def current(task, root=None):
    frozen = task.get('delivery', {}).get('frozen')
    if not frozen:
        return snapshot(task['repo'], root)
    path = Path(root) / 'candidates' / frozen['sha256'] / 'repo'
    label = 'Frozen candidate task ' + task.get('id', '?') + ' ' + frozen['sha256'] + ' at ' + str(path)
    try:
        path = repository(task, root)
        result = measured(task, path)
    except (Error, OSError) as exc:
        raise Error(label + ' unavailable: ' + str(exc) + '; use candidate status/repair') from exc
    if result['sha256'] != frozen['sha256']:
        expected = task.get('candidate', task.get('delivery', {}).get('snapshot', {}))
        old = {r['path']: r for r in expected.get('files', [])}
        new = {r['path']: r for r in result['files']}
        changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        raise Error(label + ' changed paths: ' + ', '.join(changed[:20] or ['HEAD or index']) +
                    '; use candidate repair (original is retained)')
    return result


def candidate_records(store):
    """Materialize journal facts before any potentially slow Git or file operation."""
    try:
        events = store.events()
    finally:
        store.release_views()
    retired = {e['data']['candidate_action']['sha256'] for e in events
               if e['kind'] == 'output' and e['data'].get('candidate_action', {}).get('action') == 'retire'}
    tasks, seen = [], set()
    for event in events:
        data = event['data']
        if event['kind'] != 'deliver' or not data.get('frozen') or data['frozen']['sha256'] in seen:
            continue
        sha = data['frozen']['sha256']; seen.add(sha)
        expected = store.resolve_snapshot(data['snapshot'])
        tasks.append({'id': data['task'], 'repo': expected['repo'], 'candidate': expected, 'delivery': data})
    return tasks, retired


def inventory_records(store, source_root=None):
    tasks, retired = candidate_records(store)
    root = Path(source_root) if source_root is not None else store.root
    rows = []
    for task in tasks:
        sha = task['delivery']['frozen']['sha256']
        path = root / 'candidates' / sha / 'repo'
        row = {'task': task['id'], 'sha256': sha, 'path': str(path), 'status': 'available'}
        try:
            repository(task, root)
        except Error as exc:
            rows.append(({**row, 'status': 'damaged', 'reason': str(exc)}, task))
            continue
        if not path.exists():
            row['status'] = 'retired' if sha in retired else 'missing'
        else:
            try:
                current(task, root)
            except (Error, OSError) as exc:
                row.update(status='damaged', reason=str(exc))
        rows.append((row, task))
    return rows


def inventory(store):
    return [row for row, _ in inventory_records(store)]


def freeze(store, task, candidate):
    task = plain(task)
    store.release_views()
    with cache_lock(store):
        return _freeze(store, task, candidate)


def validate_candidate(repo, files=None, *, working_only=False, label='Frozen candidate'):
    """Check what a frozen checkout adds to its delivered HEAD: untracked or changed rows by name and private-key content,
    staged-only index blobs by content, and every HEAD symlink for confinement. Content committed at HEAD is Git history."""
    from recovery_package import record_file, secret, private_key, inside
    repo = Path(repo)
    heads = {}
    for row in git(repo, 'ls-tree', '-r', '-z', 'HEAD').split(b'\0'):
        if row:
            meta, name = row.split(b'\t', 1)
            mode, _, sha = meta.split()
            heads[os.fsdecode(name)] = (mode, sha.decode('ascii'))
    if files is None:
        files = snapshot(repo)['files']
    object_format = git_object_format(repo)
    for row in files:
        rel = row['path']; path = repo / rel
        require(not Path(rel).is_absolute() and '..' not in Path(rel).parts and
                all(p.lower() != '.git' for p in Path(rel).parts), label + ' invalid path: ' + rel)
        require(all(not p.is_symlink() for p in path.parents if p.is_relative_to(repo)),
                label + ' symlinked parent refused: ' + rel)
        if row['kind'] == 'deleted':
            continue
        if path.is_symlink():
            record_file(path, repo)
            body = os.fsencode(os.readlink(path))
        else:
            require(path.is_file(), label + ' non-regular file refused: ' + rel)
            body = path.read_bytes()
        head = heads.get(rel)
        mode = b'120000' if row['kind'] == 'symlink' else b'100755' if row.get('executable') else b'100644'
        if head and head[0] == mode and git_blob_id(body, object_format) == head[1]:
            continue
        require(not secret(path, body, tracked=rel in heads), label + ' secret file refused: ' + rel +
                ('; commit the template at HEAD or ignore it before delivery' if rel not in heads else ''))
    if working_only:
        return
    uses, committed = {}, {sha for _, sha in heads.values()}
    for rel, (mode, sha) in heads.items():
        uses.setdefault(sha, []).append(('HEAD', rel, mode))
    for row in git(repo, 'ls-files', '--stage', '-z').split(b'\0'):
        if row:
            meta, name = row.split(b'\t', 1)
            mode, sha, _ = meta.split()
            if mode != b'160000':
                uses.setdefault(sha.decode('ascii'), []).append(('index', os.fsdecode(name), mode))
    for sha, body in git_blobs(repo, uses):
        for version, rel, mode in uses[sha]:
            if version == 'HEAD':
                if mode == b'120000':
                    target = os.fsdecode(body)
                    require(not Path(target).is_absolute() and inside(((repo / rel).parent / target).resolve(), repo),
                            label + ' escaping HEAD symlink refused: ' + rel)
            elif sha not in committed:
                require(not private_key(body), label + ' private-key index blob refused: ' + rel)


def tree_bytes(repo, revisions, shared_objects=()):
    """Logical blob bytes of the revisions; a blob already stored loose in another candidate is shared."""
    total = 0
    for revision in set(revisions):
        for row in git(repo, 'ls-tree', '-rlz', revision).split(b'\0'):
            if not row:
                continue
            meta = row.split(b'\t', 1)[0].split()
            if not meta[-1].isdigit():
                continue
            oid = meta[2].decode()
            if any((Path(root) / oid[:2] / oid[2:]).is_file() for root in shared_objects):
                continue
            total += int(meta[-1])
    return total


def fetch(repo, source, revisions):
    result = git_process(repo, '-c', 'gc.auto=0', '-c', 'maintenance.auto=false',
                             '-c', 'fetch.unpackLimit=2147483647',
                             'fetch', '--quiet', '--depth=1', '--no-tags', '--no-write-fetch-head', '--',
                             Path(source).resolve().as_uri(), *dict.fromkeys(revisions),
                             local_only=True, timeout=120)
    require(result.returncode == 0, 'Cannot fetch the delivered commit or required light base')


def _available(store, exclude=None):
    rows = []
    for row, task in inventory_records(store):
        if row['status'] == 'available' and (exclude is None or Path(row['path']) != Path(exclude)):
            rows.append((Path(row['path']), task))
    return rows


def working_hints(available):
    """sha256 -> files of available candidates, from their recorded manifests (no hashing here)."""
    hints = {}
    for path, task in available:
        for row in task['candidate'].get('files', []):
            if row.get('kind') == 'file':
                hints.setdefault(row['sha256'], []).append(path / row['path'])
    return reuse_index(hints)


def object_hints(available):
    """Loose Git objects have content-derived names; the same name in another candidate is the hint."""
    return reuse_index({}, roots=[path / '.git' / 'objects' for path, _ in available])


def retain_base(store, task, repo):
    if task.get('route') != 'light':
        return
    base = task['base']
    if git_probe('-C', str(repo), 'cat-file', '-e', base + '^{tree}').returncode == 0:
        return
    max_copy, max_total = limits(store)
    index = object_hints(_available(store, exclude=repo))
    metadata = repo / '.git'
    require(metadata.is_dir() and not metadata.is_symlink(), 'Frozen Git metadata must be a directory')
    try:
        # Git adds immutable objects and atomically updates shallow metadata; checkout bytes stay sealed.
        for parent, dirs, _ in os.walk(metadata, followlinks=False):
            Path(parent).chmod(0o755)
            require(all(not (Path(parent) / name).is_symlink() for name in dirs), 'Linked frozen Git directory')
        fetch(repo, task['repo'], [base])
        readonly(metadata)
        dedupe_tree(metadata / 'objects', index)
        require(size(repo.parent) <= max_copy and size(store.root / 'candidates') <= max_total,
                'Frozen storage limit exceeded while retaining light base' + QUOTA_HELP)
    finally:
        readonly(metadata)


def _freeze(store, task, candidate):
    validate_candidate(task['repo'], candidate['files'], working_only=True,
                       label='Frozen candidate ' + candidate['sha256'])
    parent = store.root / 'candidates'
    parent.mkdir(mode=0o700, exist_ok=True)
    require(not parent.is_symlink(), 'Candidate folder cannot be a symlink')
    destination = parent / candidate['sha256']
    record = {'repo': str(destination / 'repo'), 'sha256': candidate['sha256']}
    if destination.exists():
        require(current({**task, 'delivery': {'frozen': record}}, store.root) == candidate,
                'Existing frozen candidate differs')
        retain_base(store, task, destination / 'repo')
        require(measured(task, destination / 'repo') == candidate, 'Frozen checkout changed while retaining light base')
        return record
    revisions = [candidate['head']]
    if task.get('route') == 'light':
        revisions.append(task['base'])
    max_copy, max_total = limits(store)
    available = _available(store)
    index, objects = working_hints(available), object_hints(available)
    # Quotas count new allocations, not bytes shared with other candidates. Before any
    # fetch, refuse on an upper bound: working files without a recorded twin plus the
    # Git trees, which may still turn out to be shared after the fetch.
    unshared = sum((Path(task['repo']) / row['path']).lstat().st_size for row in candidate['files']
                   if row['kind'] == 'file' and not any(True for _ in index.candidates(
                       row['sha256'], 0o555 if row['executable'] else 0o444)))
    estimate = unshared + tree_bytes(task['repo'], revisions, shared_objects=objects.roots)
    retained_bytes, new_working_bytes = size(parent), 0
    require(estimate <= max_copy and retained_bytes + estimate <= max_total,
            'Frozen storage limit (new bytes; per-copy/total including quarantine)' + QUOTA_HELP)
    stage = Path(tempfile.mkdtemp(prefix='.freeze-', dir=parent))
    try:
        copied = stage / 'repo'
        git(store.root, 'init', '--quiet', str(copied))
        fetch(copied, task['repo'], revisions)
        result = git_process(copied, 'checkout', '--quiet', '--detach', candidate['head'], timeout=120)
        require(result.returncode == 0, 'Cannot check out the delivered Git head')
        listed = {row['path'] for row in candidate['files']}
        removed = [path for path in git(copied, 'ls-files', '-z').split(b'\0') if path and os.fsdecode(path) not in listed]
        if removed:
            result = git_process(copied,
                                     '--literal-pathspecs', 'rm', '--quiet', '--force', '--pathspec-from-file=-', '--pathspec-file-nul',
                                    input=b'\0'.join(removed) + b'\0', timeout=30)
            require(result.returncode == 0, 'Cannot remove checkout paths absent from the proved snapshot')
        for row in candidate['files']:
            relative = Path(row['path'])
            require(not relative.is_absolute() and '..' not in relative.parts and all(p.lower() != '.git' for p in relative.parts),
                    'Invalid frozen candidate path')
            source, target = Path(task['repo']) / relative, copied / relative
            require(all(not p.is_symlink() for p in source.parents if p.is_relative_to(Path(task['repo']))),
                    'Frozen source parent is a symlink: ' + row['path'])
            require(all(not p.is_symlink() for p in target.parents if p != copied.parent and p.is_relative_to(copied)),
                    'Frozen candidate parent is a symlink')
            if target.is_symlink() or target.is_file():
                target.unlink()
            if row['kind'] == 'deleted':
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if row['kind'] == 'symlink':
                target.symlink_to(os.readlink(source))
            else:
                mode = 0o555 if row['executable'] else 0o444
                method = None
                for hint in index.candidates(row['sha256'], mode):
                    try:
                        method = place(hint, target, sha256=row['sha256'], readonly=True)
                        break
                    except (OSError, ReuseError):
                        continue
                if method is None:
                    method = place(source, target, sha256=row['sha256'], readonly=True)
                if method == 'copy':
                    new_working_bytes += target.stat().st_blocks * 512
                index.add(row['sha256'], target)
        tracked = {os.fsdecode(path) for path in git(copied, 'ls-files', '-z').split(b'\0') if path}
        added = [os.fsencode(row['path']) for row in candidate['files'] if row['kind'] != 'deleted' and row['path'] not in tracked]
        if added:
            result = git_process(copied, '--literal-pathspecs', 'add', '--intent-to-add', '--force', '--pathspec-from-file=-', '--pathspec-file-nul',
                                    input=b'\0'.join(added) + b'\0', timeout=30)
            require(result.returncode == 0, 'Cannot retain added snapshot paths in the frozen index')
        missing = [row['path'] for row in candidate['files'] if row['kind'] == 'deleted' and row['path'] not in tracked]
        if missing:
            empty = git_process(copied, 'hash-object', '-w', '--stdin', input=b'', timeout=30)
            require(empty.returncode == 0, 'Cannot create empty frozen index placeholder')
            entries = b''.join(b'100644 ' + empty.stdout.strip() + b'\t' + os.fsencode(path) + b'\0' for path in missing)
            result = git_process(copied, 'update-index', '-z', '--index-info', input=entries)
            require(result.returncode == 0, 'Cannot retain deleted snapshot paths in the frozen index')
        require(snapshot(task['repo'], store.root) == candidate, 'Source changed while freezing delivery')
        require(measured(task, copied) == candidate,
                'Frozen copy does not match the proved source')
        readonly(stage)
        sharing = dedupe_tree(copied / '.git' / 'objects', objects)
        new_bytes = new_working_bytes + sharing['new_physical_estimate']
        require(new_bytes <= max_copy and retained_bytes + new_bytes <= max_total,
                'Frozen storage limit exceeded' + QUOTA_HELP)
        try:
            stage.rename(destination)
        except FileExistsError:
            require(current({**task, 'delivery': {'frozen': record}}, store.root) == candidate,
                    'Concurrent frozen copy differs')
        return record
    finally:
        if stage.exists():
            remove(stage)


def checkpoint(store, destination, *, source_root=None, locked=False, reuse=()):
    """Copy healthy retained candidates; damaged/missing caches cannot block journal recovery."""
    store.release_views()
    if not locked:
        require(source_root is None, 'Relocated candidate checkpoint requires its source storage lock')
        with cache_lock(store):
            return checkpoint(store, destination, locked=True, reuse=reuse)
    root = Path(source_root) if source_root is not None else store.root
    records = inventory_records(store, root)
    shared = reuse_index({})  # content placed in this checkpoint so far, across candidates
    for row, task in records:
        if row['status'] != 'available':
            continue
        source = Path(row['path'])
        validate_candidate(source, label='Frozen candidate ' + row['sha256'])
        target = Path(destination) / 'candidates' / row['sha256'] / 'repo'
        target.parent.mkdir(parents=True, mode=0o700)
        # Previous checkpoints hold the same candidate at the same relative path.
        index = reuse_index({}, roots=[Path(p) / 'candidates' / row['sha256'] / 'repo' for p in reuse])
        index.paths = shared.paths
        try:
            def copy_file(src, dst, index=index, source=source):
                info = Path(src).lstat()
                with open(src, 'rb') as stream:
                    sha = hashlib.file_digest(stream, 'sha256').hexdigest()
                mode = stat.S_IMODE(info.st_mode)
                sealed = mode in (0o444, 0o555)
                for hint in index.candidates(sha, mode, Path(src).relative_to(source), info.st_size):
                    try:
                        place(hint, dst, sha256=sha, readonly=sealed)
                        break
                    except (OSError, ReuseError):
                        continue
                else:
                    place(src, dst, sha256=sha, readonly=sealed, prefer=('clone', 'copy'))
                shared.add(sha, dst)
                return dst
            shutil.copytree(source, target, symlinks=True, copy_function=copy_file)
        except (OSError, ReuseError) as exc:
            if target.parent.exists():
                remove(target.parent)
            row.update(status='damaged', reason='Source copy unavailable: ' + str(exc))
            continue
        try:
            current(task, root)
            current(task, destination)
        except (Error, OSError) as exc:
            remove(target.parent)
            row.update(status='damaged', reason=str(exc))
    return [row for row, _ in records]


def manage(store, actor, task_id, action, reason, max_copy_mib=None, max_total_mib=None, *, sha256=None):
    if action == 'status':
        max_copy, max_total = limits(store)
        return {'candidates': inventory(store), 'bytes': size(store.root / 'candidates'),
                'max_copy_bytes': max_copy, 'max_total_bytes': max_total}
    require(store.view()['agents'][actor]['role'] == 'coordinator', 'Candidate repair/retire requires coordinator')
    require(reason and reason.strip(), 'Recorded candidate action reason required')
    store.release_views()
    with cache_lock(store):
        if action == 'limits':
            require(type(max_copy_mib) is int and type(max_total_mib) is int and
                    1 <= max_copy_mib <= max_total_mib <= 102400, 'Limits need integer MiB: 1 <= copy <= total <= 102400')
            record = {'action': action, 'max_copy_bytes': max_copy_mib * 1024 * 1024,
                      'max_total_bytes': max_total_mib * 1024 * 1024, 'reason': reason}
            require(size(store.root / 'candidates') <= record['max_total_bytes'], 'New total quota is below retained bytes; retire first')
            store.append('output', actor, {'text': 'Configure frozen candidate quotas', 'next': 'Use the recorded storage limits.',
                         'artifacts': [], 'candidate_action': record})
            return record
        if sha256 is not None:
            require(action == 'retire' and task_id is None, 'SHA retirement cannot name a current task')
            historical = next((t for t in candidate_records(store)[0] if
                               t['delivery']['frozen']['sha256'] == sha256), None)
            require(historical is not None, 'Unknown historical frozen candidate: ' + sha256)
            task_id = historical['id']
            task = historical
        else:
            task = plain(store.task(task_id))
            store.release_views()
        require(task.get('delivery', {}).get('frozen'), 'Task has no frozen delivery')
        path = repository(task, store.root)
        sha = task['delivery']['frozen']['sha256']
        record = {'action': action, 'sha256': sha, 'reason': reason}
        if action == 'retire':
            live = [t['id'] for t in store.view()['tasks'].values() if t.get('delivery', {}).get('frozen', {}).get('sha256') == sha
                    and t['status'] != 'done' and not t.get('superseded_by')]
            store.release_views()
            require(not live, 'Candidate still needed by active tasks: ' + ', '.join(live))
            store.append('output', actor, {'task': task_id, 'text': 'Retire frozen candidate ' + sha,
                         'next': 'Historical proofs remain; source cache is retired.', 'artifacts': [], 'candidate_action': record})
            if path.parent.exists():
                remove(path.parent)
        else:
            expected = task['candidate']
            require(snapshot(task['repo'], store.root) == expected, 'Repair needs the exact proved source; restore it or create a new delivery')
            if path.parent.exists():
                quarantine = path.parent.with_name('damaged-' + sha + '-' + uuid.uuid4().hex)
                path.parent.rename(quarantine)
                record['quarantine'] = str(quarantine)
            record['phase'] = 'started'
            store.append('output', actor, {'task': task_id, 'text': 'Rematerialize frozen candidate ' + sha,
                         'next': 'Read the rematerialized candidate; retained damage is evidence.', 'artifacts': [], 'candidate_action': record})
            _freeze(store, task, expected)
            record['phase'] = 'completed'
            store.append('output', actor, {'task': task_id, 'text': 'Frozen candidate rematerialized ' + sha,
                         'next': 'Review the exact restored candidate.', 'artifacts': [], 'candidate_action': record})
        return record
