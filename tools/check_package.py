"""Inspect an extracted release or a zip. Standard library only, no network, no Blender execution."""
import argparse, hashlib, json, re, struct, sys, zipfile
from pathlib import Path, PurePosixPath

def check(condition, reason):
    if not condition:
        raise ValueError(reason)

def path_ok(name):
    p = PurePosixPath(name)
    return bool(p.parts) and not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name and p.as_posix() == name

def digest(stream):
    h = hashlib.sha256()
    while chunk := stream.read(1024*1024):
        h.update(chunk)
    return h.hexdigest()

def verify(target, pin=None):
    archive = None
    if target.is_file():
        if pin:
            with target.open('rb') as f:
                check(digest(f) == pin.lower(), 'Wrong archive digest')
        archive = zipfile.ZipFile(target)
        names = archive.namelist()
        check(len(names) == len(set(names)), 'Duplicate archive entry')
        check(sum(i.file_size for i in archive.infolist()) < 4 * 1024**3, 'Unexpected package size')
        opener = archive.open
    else:
        check(target.is_dir() and pin is None, 'Directory missing or invalid archive pin')
        paths = list(target.rglob('*'))
        check(not any(p.is_symlink() or not p.resolve().is_relative_to(target.resolve()) for p in paths), 'Unsafe path')
        names = [p.relative_to(target).as_posix() for p in paths if p.is_file()]
        opener = lambda n: (target / n).open('rb')
    try:
        check(all(path_ok(n) for n in names), 'Nonportable path')
        check(len({n.casefold() for n in names}) == len(names), 'Ambiguous case mapping')
        check('SHA256SUMS.txt' in names, 'Missing SHA256SUMS.txt')
        with opener('SHA256SUMS.txt') as f:
            lines = f.read(1024*1024).decode('utf-8-sig').splitlines()
        files = {}
        for line in lines:
            h, sep, name = line.partition('  ')
            check(sep and re.fullmatch('[a-f0-9]{64}', h) and path_ok(name) and name not in files, 'Bad manifest entry')
            files[name] = h
        check(set(files) == set(names) - {'SHA256SUMS.txt'}, 'Missing or unexpected files')
        for name, pin in files.items():
            with opener(name) as f:
                check(digest(f) == pin, 'Hash mismatch: ' + name)
        with opener('AI_INDEX.json') as f:
            meta = json.load(f)
        with opener('cache_index.json') as f:
            groups = json.load(f)
        seen = set()
        for group, rows in groups.items():
            for item in rows:
                key = group + '/' + item['path']
                check(files.get(key) == item['sha256'] and key not in seen, 'Invalid cache index: ' + key)
                seen.add(key)
                with opener(key) as f:
                    sig, version, n, start, step, frames = struct.unpack('<12siiffi', f.read(32))
                    check((sig,version,n,start,step,frames) == (b'POINTCACHE2\0',1,item['points'],0.,1.,item['samples']), key)
                    check(item['bytes'] == 32 + n * frames * 12, 'Cache size mismatch: ' + key)
                    check(f.seek(0,2) == item['bytes'], 'Cache payload mismatch: ' + key)
        check(seen == {n for n in names if n.endswith('.pc2')}, 'Unlisted cache')
        check(all(n in files for n in meta['entrypoints'].values()), 'Broken entrypoint')
        return dict(ok=True, release=meta['release'], checked=len(files), caches=len(seen), files=meta['entrypoints'])
    finally:
        if archive:
            archive.close()

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--sha256', help='Optional trusted SHA-256 for a zip')
    args = p.parse_args()
    try:
        print(json.dumps(verify(args.input, args.sha256), ensure_ascii=False))
    except Exception as e:
        print(json.dumps({'ok':False,'error':str(e)}), file=sys.stderr)
        sys.exit(1)
