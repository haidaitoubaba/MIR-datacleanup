from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Empty, SimpleQueue
from subprocess import run
from threading import Event
from zipfile import BadZipFile

import streamlit as st

from auto_cleanup import prepare_batch, review_options, run_batch
from dataset_export import export_cleaned, export_review_only, overview, source_workbook
from desktop_session import DesktopReview, record_history
from local_picker import browse_local_path
from offline import offline_html
from session_creation import create_session, inspect_inputs


UI = Path(__file__).with_name("workbench")
KEY = "pca_workbench"

st.set_page_config(
    page_title="MIR Cleanup · PCA and calibration review",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"Get Help": None, "Report a bug": None, "About": None},
)


def change_session(desktop):
    st.session_state.desktop = desktop
    st.session_state.open_revision = st.session_state.get("open_revision", 0) + 1


@st.cache_resource
def background_executor():
    return ThreadPoolExecutor(max_workers=1)


def import_action(event):
    kind = event["kind"]
    if st.session_state.get("auto_job") is not None:
        raise ValueError("Wait for automatic cleanup to finish.")
    if kind == "new-poll":
        job = st.session_state.get("import_job")
        if job is None:
            return
        future, updates = job
        st.session_state.import_poll = event["poll"]
        while True:
            try:
                st.session_state.import_progress = updates.get_nowait()
            except Empty:
                break
        if not future.done():
            return
        del st.session_state.import_job
        review, warning = future.result()
        change_session(review)
        st.session_state.import_feedback = {"created": str(review.source)}
        return f"Created Cleanup session at {review.source}.{warning}"
    if st.session_state.get("import_job") is not None:
        raise ValueError("A Cleanup session is already being created.")
    if kind == "new-browse":
        field = event.get("field")
        path = browse_local_path(field)
        st.session_state.import_feedback = {"field": field, "path": path}
        return
    paths = tuple(event.get(field) for field in ("workbook", "spectra", "output"))
    if kind == "new-inspect":
        st.session_state.pop("import_inputs", None)
        inputs = inspect_inputs(*paths)
        st.session_state.import_inputs = (paths, inputs)
        st.session_state.import_feedback = {"preview": inputs.preview()}
        return
    if kind == "new-create":
        checked_paths, inputs = st.session_state.get("import_inputs", (None, None))
        if paths != checked_paths:
            raise ValueError("Run Check inputs after changing any path.")
        updates = SimpleQueue()
        st.session_state.import_progress = "Verifying the reference workbook…"
        st.session_state.import_poll = 0
        future = background_executor().submit(create_session, inputs, event.get("selected"), updates.put)
        st.session_state.import_job = (future, updates)
        return
    raise ValueError("Unknown new-session action.")


def auto_action(desktop, event):
    if desktop is None:
        raise ValueError("Open or create a Cleanup session first.")
    kind = event["kind"]
    job = st.session_state.get("auto_job")
    if kind == "auto-poll":
        if job is None:
            return None
        job["poll"] = event["poll"]
        while True:
            try:
                job["progress"] = job["updates"].get_nowait()
            except Empty:
                break
        if not job["future"].done():
            return None
        del st.session_state.auto_job
        result = job["future"].result()
        change_session(result)
        return f"Automatic cleanup copy saved to {result.source}"
    if kind == "auto-stop" and job is not None:
        job["stop"].set()
        return None
    if job is not None:
        raise ValueError("Automatic cleanup is already running.")
    if event.get("revision") != desktop.revision:
        raise ValueError("The review changed. Reopen Auto Cleanup and check the selected properties.")
    if kind == "auto-browse":
        st.session_state.auto_feedback = {"path": browse_local_path("output")}
        return None
    if kind == "auto-review":
        name, stage = event.get("name"), event.get("targetStage")
        option = next((item for item in review_options(desktop) if item["property"] == name), None)
        if option is None or stage not in {"PCA", option["stage"]} | ({"A"} if option["stage"] == "B" else set()):
            raise ValueError("That review stage is unavailable. Reopen Auto Cleanup and check the property.")
        desktop.select(name)
        st.session_state.review_navigation = {"property": name, "stage": stage,
                                              "automatic": bool(event.get("automatic"))}
        return None
    if kind != "auto-start":
        raise ValueError("Unknown automatic cleanup action.")
    parent, entries = prepare_batch(desktop, event.get("selected"), event.get("path"))
    updates, stop = SimpleQueue(), Event()
    future = background_executor().submit(run_batch, desktop, parent, entries, updates.put, stop.is_set)
    st.session_state.auto_job = {
        "future": future, "updates": updates, "stop": stop, "poll": 0,
        "progress": {"message": "Preparing automatic cleanup…", "results": entries},
    }
    return None


def execute_action(event):
    desktop = st.session_state.get("desktop")
    kind = event.get("kind")
    if isinstance(kind, str) and kind.startswith("new-"):
        return import_action(event)
    if st.session_state.get("import_job") is not None:
        raise ValueError("Wait for the new session to finish creating.")
    if isinstance(kind, str) and kind.startswith("auto-"):
        return auto_action(desktop, event)
    if st.session_state.get("auto_job") is not None:
        raise ValueError("Wait for automatic cleanup to finish.")
    if kind == "browse-desktop":
        st.session_state.desktop_pick = {"path": browse_local_path("session")}
        return None
    if kind == "open-desktop":
        path = str(event.get("path", "")).strip()
        if not path:
            raise ValueError("Enter a desktop Cleanup session folder or its session.json path.")
        incoming = DesktopReview(path)
        change_session(incoming)
        return "Desktop session opened. Save a copy to keep your review edits."
    if desktop is None:
        raise ValueError("Open or create a Cleanup session first.")
    if kind == "offline-viewer":
        st.session_state.offline_document = {
            "requestId": event["requestId"],
            "html": offline_html(desktop.all_property_data(), event.get("property")),
        }
        return None
    if kind == "select-property":
        desktop.select(event.get("name"))
        return None
    if kind == "save-copy":
        path = desktop.save_as(str(event.get("path", "")))
        return f"Saved Cleanup review copy to {path}"
    if kind == "open-export-folder":
        folder = desktop.last_export
        if (folder is None or desktop.export_revision != desktop.revision
                or event.get("revision") != desktop.revision):
            raise ValueError("Export the cleaned dataset first.")
        if not folder.is_dir():
            raise ValueError("The export folder has been moved or is unavailable.")
        result = run(["/usr/bin/open", "-a", "Finder", str(folder)], capture_output=True, text=True)
        if result.returncode:
            raise OSError(result.stderr.strip() or "Could not open the export folder in Finder.")
        return "Opened the export folder in Finder."
    if kind in {"export-cleaned", "export-review", "locate-workbook"}:
        if event.get("revision") != desktop.revision:
            raise ValueError("The review changed. Recheck the current export overview.")
        path = str(event.get("path", "")).strip()
        if not path:
            raise ValueError("Enter the local path first.")
        if kind == "export-cleaned":
            return f"Exported cleaned dataset to {export_cleaned(desktop, path)}"
        if kind == "export-review":
            return f"Exported review Excel to {export_review_only(desktop, path)}"
        matching = source_workbook(desktop.state, path)
        if str(matching) != desktop.state["source"]:
            desktop.state["source"] = str(matching)
            record_history(desktop.state, "Relocated source workbook (web)")
            desktop.revision += 1
            desktop.changed = True
        return "Verified the original reference workbook."
    return desktop.apply(event)


def handle_action():
    event = st.session_state[KEY].action
    if not isinstance(event, dict):
        return
    try:
        message = execute_action(event)
    except (ValueError, OSError, KeyError, TypeError, ArithmeticError, SyntaxError, BadZipFile) as exc:
        if str(event.get("kind", "")).startswith("new-"):
            st.session_state.import_feedback = {"error": str(exc)}
        elif str(event.get("kind", "")).startswith("auto-"):
            st.session_state.auto_feedback = {"error": str(exc)}
        elif event.get("kind") == "browse-desktop":
            st.session_state.desktop_pick = {"error": str(exc)}
        else:
            st.session_state.notice = {"message": str(exc), "error": True}
    else:
        if message:
            st.session_state.notice = {"message": message, "error": False}
        following = {"finish": "A", "finish-a": "B", "finish-b": "Export"}.get(event["kind"])
        if following:
            st.session_state.review_navigation = {"property": event["property"], "stage": following}


st.markdown(
    """<style>
    [data-testid="stHeader"] { display: none; }
    [data-testid="stMainBlockContainer"] { padding: 0; max-width: none; }
    [data-testid="stMainBlockContainer"] > div { gap: 0; }
    </style>""",
    unsafe_allow_html=True,
)
workbench = st.components.v2.component(
    "mir_cleanup_pca",
    html=(UI / "workbench.html").read_text(),
    css=(UI / "workbench.css").read_text(),
    js="\n".join((UI / name).read_text() for name in ("chart.mjs", "new-session.mjs", "auto-cleanup.mjs", "workbench.mjs")),
)
notice = st.session_state.pop("notice", None)
desktop = st.session_state.get("desktop")
if desktop is None:
    data = {"mode": "empty", "notice": notice}
else:
    data = desktop.workbench_data(notice)
    data["exportOverview"] = overview(desktop)
    data["autoCleanup"] = {"properties": review_options(desktop), "parent": str(desktop.source.parent),
                           "report": desktop.state.get("auto_cleanup")}
data["openRevision"] = st.session_state.get("open_revision", 0)
if navigation := st.session_state.pop("review_navigation", None):
    data["reviewNavigation"] = navigation
if document := st.session_state.pop("offline_document", None):
    data["offlineDocument"] = document
if st.session_state.get("import_job") is not None:
    data["importProgress"] = {"message": st.session_state.import_progress, "poll": st.session_state.import_poll}
if feedback := st.session_state.pop("import_feedback", None):
    data["importFeedback"] = feedback
if picked := st.session_state.pop("desktop_pick", None):
    data["desktopPick"] = picked
if job := st.session_state.get("auto_job"):
    data["autoProgress"] = {**job["progress"], "poll": job["poll"], "stopping": job["stop"].is_set()}
if feedback := st.session_state.pop("auto_feedback", None):
    data["autoFeedback"] = feedback
workbench(data=data, key=KEY, on_action_change=handle_action)
