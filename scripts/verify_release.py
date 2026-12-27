"""Audit a source release. Only --update-manifest writes to the checkout."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import posixpath
import re
import stat
import tempfile
from urllib.parse import unquote
import zlib

ROOT = Path(__file__).absolute().parents[1]
MANIFEST = 'SHA256SUMS.txt'
DRIVER = 'drivers/inpoutx64.sys'
PINNED = {
    DRIVER: 'f8965fdce668692c3785afa3559159f9a18287bc0d53abb21902895a8ecf221b',
    'assets/verified-policy.json': '47eb06f17c625c79479256c424b08b3b554851908c5c5ca85df9a6b43a0e6997',
}
RUNTIME = ('evidence/panel/', 'evidence/packaging/', 'evidence/ec/stage13/', '.build/', 'build/', 'dist/', '__pycache__/')
BAD_SUFFIX = {'.rom', '.bin', '.sys', '.dll', '.exe', '.zip', '.pem', '.key', '.log', '.pyc', '.dmp', '.efi', '.cap', '.pfx', '.7z'}
ALLOWED_PNG = {'assets/preview-holding.png', 'assets/preview-error.png'}
PUBLIC_EVIDENCE = {'evidence/README.md', 'evidence/ec/README.md'}


def is_reparse(info):
    return stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT


def safe_name(rel):
    return (rel.isprintable() and not any(c in rel for c in '\\:<>|"?*')
            and all(part and part == part.strip() and not part.endswith('.') for part in rel.split('/')))


def check_preview(data):
    """Inspect PNG chunks, including trailing bytes, without decoding pixels."""
    invalid = 'Invalid preview PNG'
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        return invalid
    off = 8
    while off + 12 <= len(data):
        n = int.from_bytes(data[off:off+4], 'big')
        chunk = data[off+4:off+8]
        end = off + n + 12
        if end > len(data) or (off == 8 and chunk != b'IHDR'):
            return invalid
        if zlib.crc32(data[off+4:end-4]) != int.from_bytes(data[end-4:end], 'big'):
            return invalid
        if chunk in (b'tEXt', b'zTXt', b'iTXt', b'eXIf'):
            return 'PNG metadata requires review'
        if chunk == b'IEND':
            return None if not n and end == len(data) else invalid
        off = end
    return invalid


def local_targets(text):
    for match in re.finditer(r'!?\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))\)', text):
        target = (match[1] or match[2]).split('#', 1)[0].split('?', 1)[0]
        if not target or re.match(r'^(?:https?|mailto):', target, re.I):
            continue
        yield unquote(target).replace('\\', '/')


def scan(updating=False):
    problems, files, links = [], {}, []
    paths, names = {'.'}, set()
    manifest_text = None
    if any(is_reparse(p.lstat()) for p in (*reversed(ROOT.parents), ROOT)):
        raise ValueError('Release root or parent is a reparse point')

    def visit(directory):
        nonlocal manifest_text
        for p in sorted(directory.iterdir()):
            rel = p.relative_to(ROOT).as_posix()
            if p.name == '.git' or p.name == '__pycache__' or any(rel == d.rstrip('/') or rel.startswith(d) for d in RUNTIME):
                continue
            key = rel.casefold()
            if not safe_name(rel) or key in names or (key == MANIFEST.casefold() and rel != MANIFEST):
                problems.append('Unsafe or ambiguous release path: ' + rel)
                continue
            names.add(key)
            info = p.lstat()
            if is_reparse(info):
                problems.append('Reparse path: ' + rel)
                continue
            paths.add(rel)
            if stat.S_ISDIR(info.st_mode) and rel != MANIFEST:
                visit(p)
                continue
            if not stat.S_ISREG(info.st_mode):
                problems.append('Expected a regular file: ' + rel)
                continue
            if ((p.suffix.lower() in BAD_SUFFIX and rel != DRIVER)
                    or p.name.lower().startswith('.env') or p.name.lower() in {'deployment.json', 'deployment.json.tmp'}):
                problems.append('Excluded private/binary material: ' + rel)
                continue
            if (key.startswith(('reference/', 'archives/'))
                    or (key.startswith('evidence/') and rel not in PUBLIC_EVIDENCE)):
                problems.append('Private or third-party tree: ' + rel)
                continue
            data = p.read_bytes()
            files[rel] = hashlib.sha256(data).hexdigest()
            if rel == DRIVER:
                continue
            if rel in ALLOWED_PNG:
                issue = check_preview(data)
                if issue:
                    problems.append(issue + ': ' + rel)
                continue
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                problems.append('Unexpected non-text file: ' + rel)
                continue
            if '\x00' in text:
                problems.append('Unexpected NUL byte: ' + rel)
                continue
            if rel == MANIFEST:
                manifest_text = text
            rules = {
                'private profile path': r'(?i)[a-z]:[\\/]+Users[\\/]+[^\s"\']+',
                'email address': r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b',
                'GitHub token': r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b',
                'OpenAI-like token': r'\bsk-[A-Za-z0-9_-]{20,}\b',
                'private key': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                'MAC address': r'(?i)\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b',
            }
            for label, pattern in rules.items():
                if re.search(pattern, text) and not (label == 'email address' and rel.startswith('licenses/')):
                    problems.append(label + ': ' + rel)
            if p.suffix.lower() == '.py':
                try:
                    ast.parse(text, filename=rel)
                except SyntaxError as exc:
                    problems.append('Python syntax: ' + rel + ': ' + str(exc))
            if p.suffix.lower() == '.md':
                links.extend((rel, target) for target in local_targets(text))

    visit(ROOT)
    for rel, digest in PINNED.items():
        if files.get(rel) != digest:
            problems.append('Required file missing or pinned SHA-256 mismatch: ' + rel)
    # Only consult the audited tree. Never open paths supplied by a document.
    if updating:
        paths.add(MANIFEST)
    for rel, target in links:
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), target))
        if ':' in target or resolved.startswith(('/', '../')) or resolved == '..':
            problems.append('Link outside release: ' + rel + ' -> ' + target)
        elif resolved not in paths:
            problems.append('Missing local link: ' + rel + ' -> ' + target)
    return files, problems, len(links), manifest_text


def parse_manifest(text, problems):
    expected, seen = {}, {MANIFEST.casefold()}
    if not text:
        problems.append('Empty ' + MANIFEST)
    for number, line in enumerate(text.splitlines(), 1):
        sha, sep, rel = line.partition('  ')
        if not sep or not re.fullmatch('[0-9a-f]{64}', sha):
            problems.append(f'{MANIFEST}:{number}: expected SHA-256, two spaces and path')
        elif not safe_name(rel) or rel.casefold() in seen:
            problems.append(f'{MANIFEST}:{number}: unsafe or duplicate manifest path')
        else:
            seen.add(rel.casefold())
            expected[rel] = sha
    return expected


def write_manifest(actual):
    # A failed write or rename must leave the last usable manifest intact.
    data = ''.join(f'{actual[p]}  {p}\n' for p in sorted(actual, key=str.casefold)).encode('utf-8')
    stream = tempfile.NamedTemporaryFile(dir=ROOT, prefix=MANIFEST + '.', delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        temporary.replace(ROOT / MANIFEST)
    finally:
        temporary.unlink(missing_ok=True)


def check_manifest(files, text, problems, updating):
    if text is None and not updating:
        problems.append('Missing frozen ' + MANIFEST)
        return False
    expected = parse_manifest(text, problems) if text is not None else {}
    actual = {p: h for p, h in files.items() if p != MANIFEST}
    if problems:
        return False
    if updating:
        write_manifest(actual)
        return True
    for rel in sorted(expected.keys() ^ actual.keys()):
        problems.append(('Missing release file: ' if rel in expected else 'Unlisted release file: ') + rel)
    for rel in sorted(expected.keys() & actual.keys()):
        if expected[rel] != actual[rel]:
            problems.append('Changed release file: ' + rel)
    return False


def audit(*, audit_only=False, update_manifest=False):
    files, problems, links, updated = {}, [], 0, False
    try:
        files, problems, links, text = scan(update_manifest)
        if not audit_only and not problems:
            updated = check_manifest(files, text, problems, update_manifest)
    except OSError as exc:
        problems.append('Release file operation failed: ' + (exc.strerror or type(exc).__name__))
    except ValueError as exc:
        problems.append(str(exc))
    return files, problems, links, updated


def verified_files():
    """Return hashes, including the manifest, only after a complete read-only audit."""
    files, problems, _, _ = audit()
    if problems:
        raise ValueError('\n'.join(problems))
    return files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--audit-only', action='store_true', help='Scan without comparing the manifest')
    mode.add_argument('--update-manifest', action='store_true', help='Regenerate SHA256SUMS.txt after a clean audit')
    args = parser.parse_args(argv)
    files, problems, links, updated = audit(**vars(args))
    result = {'passed': not problems, 'scanned_files': len(files), 'local_links_checked': links,
              'manifest_updated': updated,
              'problems': problems, 'audit_only': args.audit_only, 'hardware_calls': 0,
              'scope': 'Pattern-based public-content audit and integrity; not a guarantee against every secret'}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not problems else 2


if __name__ == '__main__':
    raise SystemExit(main())
