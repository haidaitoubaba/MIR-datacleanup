"""Native macOS path picker for the local Cleanup web app."""
from pathlib import Path
import subprocess


def browse_local_path(field):
    prompts = {"workbook": "Choose the original reference Excel",
               "spectra": "Choose the OPUS spectra folder", "output": "Choose the new-session output folder",
               "session": "Choose session.json in a saved Cleanup session folder"}
    if field not in prompts:
        raise ValueError("Choose a valid path field.")
    type_identifier = {"workbook": "org.openxmlformats.spreadsheetml.sheet", "session": "public.json"}.get(field)
    chooser = "choose file" if type_identifier else "choose folder"
    file_type = f' of type {{"{type_identifier}"}}' if type_identifier else ""
    script = ("use scripting additions\non run argv\n"
              f"set pickedFile to {chooser} with prompt (item 1 of argv){file_type}\n"
              "return POSIX path of pickedFile\nend run")
    try:
        result = subprocess.run(["/usr/bin/osascript", "-e", script, prompts[field]],
                                capture_output=True, text=True, timeout=180, check=False)
    except subprocess.TimeoutExpired as exc:
        raise ValueError("The file picker timed out. Browse again or paste the local path.") from exc
    if result.returncode:
        if "(-128)" in result.stderr:
            return None
        raise ValueError("Could not open the macOS picker. Paste the local path and try again.")
    path = result.stdout.rstrip("\n")
    if field == "session" and Path(path).name != "session.json":
        raise ValueError("Choose the session.json file inside the saved Cleanup session folder.")
    return path
