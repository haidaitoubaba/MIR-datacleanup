# MIR Cleanup Web

A local Streamlit app for reviewing and cleaning soil mid-infrared (MIR) spectra. Open a saved MIR Cleanup session or create one from a reference Excel workbook and OPUS spectra. Review PCA and the two calibration halves, run Auto Cleanup on selected properties, and export the cleaned workbook and review records.

## Start from the ZIP on macOS

1. Download [MIR-Cleanup-Web-v1.0.1.zip](https://github.com/haidaitoubaba/MIR-datacleanup-web/releases/download/v1.0.1/MIR-Cleanup-Web-v1.0.1.zip). Double-click the ZIP in Finder to extract it, then open the extracted folder `MIR Cleanup Web Frozen 2026-11-26`.
2. Install [Python 3.15.2 for macOS](https://www.python.org/downloads/macos/) if needed. This release was verified on an Apple Silicon Mac with Python 3.15.2.
3. Double-click `Open MIR Clean Up App.command`. Keep the extracted files together. The first launch needs an internet connection to install dependencies.
4. The web app opens at [http://127.0.0.1:8515/](http://127.0.0.1:8515/). Open this address in your browser if the tab does not open automatically. Keep the Terminal window open while using the app.
5. Choose **New session…** to start from an Excel reference workbook and an OPUS spectra folder, or **Open desktop session…** to load a saved Cleanup session. To stop the app, press **Control+C** in the Terminal window.

If double-clicking the launcher does not start the app, use Terminal. If the ZIP was extracted in Downloads, run:

```bash
cd ~/Downloads/"MIR Cleanup Web Frozen 2026-11-26"
bash "./Open MIR Clean Up App.command"
```
