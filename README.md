# MIR Cleanup

MIR Cleanup supports review and cleanup of mid-infrared (MIR) spectra and reference data before modelling. Open a reference Excel workbook and its OPUS spectra, review PCA and the two calibration halves, run automatic cleanup on selected properties, and export the cleaned workbook with a record of every decision. Your input data and saved sessions stay separate from the application.

The web app is the current version of MIR Cleanup. It runs on your Mac and opens in your browser, and it can open sessions saved by the earlier desktop apps.

| Edition | Version | Download |
| --- | --- | --- |
| Web app (current) | 1.0.1 | [Web 1.0.1 release](https://github.com/haidaitoubaba/MIR-datacleanup-web/releases/tag/v1.0.1) |
| Mac desktop app (earlier edition) | 1.4.0 | [Releases](https://github.com/haidaitoubaba/MIR-datacleanup/releases) |
| Windows desktop app (earlier edition) | 1.4.0 | [Windows 1.4.0 release](https://github.com/haidaitoubaba/MIR-datacleanup-windows/releases/tag/v1.4.0) |

Releases published before the editions were combined stay on their original pages. New releases are published here.

## How to use it

- Web app: follow the [web app instructions](web/README.md).
- Mac desktop app: see the [Mac app guide](docs/MAC_APP_GUIDE.md) and the [workflow diagram](docs/MIR_CLEANUP_WORKFLOW.md).
- Windows desktop app: see the [Windows app guide](windows/WINDOWS_APP_GUIDE.md) and the [release notes](windows/RELEASE_NOTES.md).

## Repository layout

- `web/`: the web app.
- `desktop/`: source code, tests and build specifications shared by the Mac and Windows desktop apps.
- `windows/`: Windows build and packaging scripts, the Windows guide and the verification records.
- `docs/`: the Mac guide and the workflow diagram.

## Build the Mac app

Use Python 3.12 on an Apple Silicon Mac. From the repository root:

```sh
python -m pip install -r desktop/requirements-build.txt
python -m PyInstaller --noconfirm --distpath Build/dist --workpath Build/work "desktop/MIR Cleanup.spec"
```

The application is written to `Build/dist/MIR Cleanup.app`.

## Build the Windows app

Run `windows/build-windows.ps1` in PowerShell with Python 3.12 x64 available through `py`, or pass `-Python 'C:\path\to\python.exe'`. The script creates its own environment, installs the Windows dependency lock, runs the tests and writes the app to `windows/Portable/MIR Cleanup`. It stops if any step fails. The test log is saved at `windows/Build/regression-tests.log`.

### Verify a packaged Windows build

From PowerShell in the `windows` folder, use absolute paths and a **new** output directory:

```powershell
& '.\Portable\MIR Cleanup\MIR Cleanup.exe' --verify-windows --data 'C:\path\to\test-data' --verification-output "$PWD\Build\verification"
```

The command tests manual and automatic cleanup on `202_STC` and `202_STN` by default. Use `--properties` followed by exact sheet names or `--properties all` to check a different set. `verification.json` records invalid sheets, progress, the executable checksum and the final result. Inputs are hashed before and after the run. The generated exports are test data.

To reproduce a source baseline, run `Build/venv/Scripts/python.exe ../desktop/mir_cleanup_app.py` with the same verification flags and a different output directory. Use `../desktop/compare_verification.py` with the source baseline session, the packaged manual session, and `Verification/numerical-parity.json` as the output. Pass `--packaged-report Build/verification/verification.json` to record the executable checksum with the comparison. Run `Build/venv/Scripts/python.exe package-windows.py` to create the release ZIP and its checksum. Packaging checks that the validation and parity reports match the executable being distributed.

### Clean-machine acceptance

Copy the ZIP and test data to a Windows 11 x64 machine without Python. Extract the entire ZIP. Launch the app, complete a session through PCA, A/B review and export, then reopen the saved session. Check file dialogs, the offline viewer, workbook opening, appearance and display scaling. Run packaged verification from the extracted `MIR Cleanup` folder and retain the JSON report.

## Tests

GitHub Actions checks every pull request. `python scripts/ci_web.py` installs the web app's locked dependencies with Python 3.15 and checks that every module loads. `python scripts/ci_quality.py` runs the desktop tests on Linux, macOS and Windows. The desktop apps are not packaged automatically; build them by hand as described above. One desktop test uses the real reference workbook and runs only when `MIR_CLEANUP_REAL_WORKBOOK` points to it.

## Release tags

Web app releases use `web-vX.Y.Z`. Desktop releases use `vX.Y.Z` and carry both the Mac and Windows downloads.
