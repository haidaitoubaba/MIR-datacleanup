"""Install the web app's locked dependencies and check that every module loads."""
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
MODULES = ['auto_cleanup', 'calibration', 'dataset_export', 'desktop_session',
           'export_figures', 'local_picker', 'offline', 'session_creation']


def run(*command, **kwargs):
    print('+', ' '.join(map(str, command)), flush=True)
    subprocess.run(command, check=True, **kwargs)


if __name__ == '__main__':
    folder = ROOT / '.ci' / 'web'
    venv.create(folder, with_pip=True, clear=True)
    python = folder / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    run(python, '-m', 'pip', 'install', '-q', '-r', WEB / 'requirements-lock.txt')
    run(python, '-m', 'pip', 'check')
    run(python, '-m', 'compileall', '-q', WEB)
    run(python, '-c', 'import ' + ', '.join(MODULES), cwd=WEB)
