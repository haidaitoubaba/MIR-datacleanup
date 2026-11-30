"""Install pinned dependencies and run the desktop tests and web app checks."""
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / 'desktop'
WEB = ROOT / 'web'
# Qt needs these system libraries to run headless on Ubuntu runners.
QT_LINUX_LIBRARIES = ['libegl1', 'libgl1', 'libxkbcommon0', 'libfontconfig1', 'libdbus-1-3']


def run(*command, **kwargs):
    print('+', ' '.join(map(str, command)), flush=True)
    subprocess.run(command, check=True, **kwargs)


def environment(folder):
    venv.create(folder, with_pip=True, clear=True)
    return folder / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def desktop_tests(python):
    lock = 'requirements-windows-lock.txt' if os.name == 'nt' else 'requirements-build.txt'
    run(python, '-m', 'pip', 'install', '-q', '-r', DESKTOP / lock)
    run(python, '-m', 'pip', 'check')
    env = {**os.environ, 'QT_QPA_PLATFORM': 'offscreen', 'PYTHONIOENCODING': 'utf-8'}
    run(python, '-m', 'unittest', 'discover', '-s', DESKTOP, '-t', DESKTOP, '-p', 'test_*.py', '-v', env=env)


def web_checks(python):
    run(python, '-m', 'pip', 'install', '-q', '-r', WEB / 'requirements.txt')
    run(python, '-m', 'pip', 'check')
    run(python, '-m', 'compileall', '-q', WEB)
    modules = 'auto_cleanup, calibration, dataset_export, desktop_session, export_figures, local_picker, offline, session_creation'
    run(python, '-c', f'import {modules}', cwd=WEB)


if __name__ == '__main__':
    if sys.platform == 'linux' and os.environ.get('CI'):
        run('sudo', 'apt-get', 'update', '-q')
        run('sudo', 'apt-get', 'install', '-y', '-q', *QT_LINUX_LIBRARIES)
    work = ROOT / '.ci'
    desktop_tests(environment(work / 'desktop'))
    if '--desktop-only' not in sys.argv:
        web_checks(environment(work / 'web'))
