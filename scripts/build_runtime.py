"""Build a fresh onedir bundle from a verified checkout. No hardware access."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig

if __package__:
    from . import verify_release
else:  # python -B scripts/build_runtime.py
    import verify_release

ROOT = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from portable_runtime import VERSION, safe_path, verify_policy_record

# Rebuilding the source manifest alone must never opt new files into the runtime.
POLICY = 'assets/verified-policy.json'
SUPPORT_FILES = frozenset({
    'README.md', 'README.en.md', 'LICENSE_STATUS.md', 'THIRD_PARTY_NOTICES.md',
    'CHANGELOG.md', 'VERSION', 'PACKAGING_REVISION', 'RELEASE_NOTES.md',
    'SECURITY.md', 'CONTRIBUTING.md',
    'drivers/inpoutx64.sys', 'assets/preview-holding.png', 'assets/preview-error.png',
    'licenses/InpOut.txt', 'licenses/PyInstaller.txt', 'licenses/Python.txt', 'licenses/Tcl-Tk.txt',
    'docs/APPEARANCE.md', 'docs/ARCHITECTURE.md', 'docs/COMPATIBILITY.md',
    'docs/DEPLOYMENT.md', 'docs/DEVELOPMENT.md', 'docs/GITHUB_UPLOAD.md',
    'docs/HOLDING_SAMPLES.json', 'docs/PROJECT_LAYOUT.md', 'docs/PROJECT_STATUS.md',
    'docs/PROTOCOL.md', 'docs/PUBLICATION.md', 'docs/SOURCES.json', 'docs/SOURCES.md',
    'docs/TESTED_MODEL.md', 'docs/TESTED_MODEL_SAMPLES.json', 'docs/TROUBLESHOOTING.md',
    'docs/TUTORIAL.md', 'docs/USAGE.md', 'docs/VALIDATION.md',
})


def check_environment():
    if sys.platform != 'win32' or sys.maxsize <= 2**32 or sysconfig.get_platform() != 'win-amd64':
        raise RuntimeError('Use Windows x64 Python 3.12 with Tk')
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError('Python 3.12 is required')
    try:
        import tkinter  # Import _tkinter without opening a window.
    except ImportError as exc:
        raise RuntimeError('Python with Tcl/Tk is required') from exc


def check_inputs():
    files = verify_release.verified_files()
    required = SUPPORT_FILES | {POLICY, 'portable_entry.py', 'build-requirements.txt'}
    missing = required - files.keys()
    unexpected = {p for p in files if p.startswith(('drivers/', 'licenses/', 'docs/', 'assets/'))} - required
    if missing or unexpected:
        raise RuntimeError(f'Review runtime file list: missing={sorted(missing)}, unexpected={sorted(unexpected)}')
    if (ROOT / 'VERSION').read_text(encoding='utf-8').strip() != VERSION:
        raise RuntimeError('VERSION does not match portable_runtime.VERSION')
    verify_policy_record()
    return files


def copy_support_files(bundle, files):
    # The reviewed analysis record belongs inside PyInstaller's resource tree.
    embedded = safe_path(bundle / '_internal' / POLICY)
    if hashlib.sha256(embedded.read_bytes()).hexdigest() != files[POLICY]:
        raise RuntimeError('Embedded policy record mismatch')
    for rel in sorted(SUPPORT_FILES):
        data = safe_path(ROOT / rel).read_bytes()
        if hashlib.sha256(data).hexdigest() != files[rel]:
            raise RuntimeError('Source changed after verification: ' + rel)
        dest = safe_path(bundle / rel)
        dest.parent.mkdir(exist_ok=True)
        with dest.open('xb') as stream:
            stream.write(data)


def main():
    check_environment()
    files = check_inputs()
    base = safe_path(ROOT / '.build')
    if base.exists():
        raise RuntimeError('Existing .build retained; use a fresh source checkout')
    base.mkdir()
    for folder in ('temp', 'cache', 'deps', 'pyinstaller-cache'):
        (base / folder).mkdir()
    env = os.environ.copy()
    env.update(TEMP=str(base / 'temp'), TMP=str(base / 'temp'), PYTHONNOUSERSITE='1',
               PYTHONDONTWRITEBYTECODE='1', PIP_CACHE_DIR=str(base / 'cache'), PIP_CONFIG_FILE=os.devnull,
               PIP_DISABLE_PIP_VERSION_CHECK='1', PYINSTALLER_CONFIG_DIR=str(base / 'pyinstaller-cache'))
    subprocess.run([
        sys.executable, '-B', '-m', 'pip', 'install', '--only-binary=:all:',
        '--require-hashes', '--no-compile', '--target', str(base / 'deps'),
        '-r', str(ROOT / 'build-requirements.txt')
    ], cwd=ROOT, env=env, check=True)
    env['PYTHONPATH'] = str(base / 'deps')
    subprocess.run([
        sys.executable, '-B', '-m', 'PyInstaller', '--onedir', '--windowed', '--noupx',
        '--name', 'BatteryPanel', '--paths', str(ROOT / 'tools'), '--add-data',
        str(ROOT / POLICY) + ';assets', '--distpath', str(base / 'dist'),
        '--workpath', str(base / 'work'), '--specpath', str(base), str(ROOT / 'portable_entry.py')
    ], cwd=ROOT, env=env, check=True)
    bundle = safe_path(base / 'dist/BatteryPanel')
    if verify_release.verified_files() != files:
        raise RuntimeError('Source checkout changed during the build')
    copy_support_files(bundle, files)
    (bundle / 'evidence').mkdir()
    (bundle / 'RELEASE_VALIDATION.json').write_text(json.dumps({
        'application_version': VERSION,
        'local_rebuild_untested': True, 'hardware_calls_during_build': 0,
        'driver_loads_during_build': 0,
        'scope': 'Published validation documents describe the earlier release; this rebuilt executable requires its own verification.'
    }, indent=2) + '\n', encoding='utf-8')
    lines = []
    for item in sorted(bundle.rglob('*')):
        safe_path(item)
        if item.is_file():
            lines.append(hashlib.sha256(item.read_bytes()).hexdigest() + '  ' + item.relative_to(bundle).as_posix())
    (bundle / 'SHA256SUMS.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('Bundle:', bundle)


if __name__ == '__main__':
    main()
