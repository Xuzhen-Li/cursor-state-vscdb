#!/usr/bin/env python3
"""Generate the cursor-state-vscdb teaching schematics (schematic only).

Numbers shown are the measurements reported in this repository's README and docs.
Writes PNG files to the parent folder of this script's folder. Existing files are never overwritten.
Usage: python3 generate_figures.py [output_dir]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from draw_helpers import Canvas, PAL, INK, MUTED  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
TAG = "Schematic / 教学示意图 - drawn from the repository docs; numbers are those reported there"


def out(name):
    return os.path.join(OUT, name)


def rows(c, x, y, lines, size=22, step=34, fill=INK, mono=False, center_w=None):
    for ln in lines:
        if center_w:
            c.text(x + center_w / 2, y, ln, size, False, fill, mono=mono, anchor="ma")
        else:
            c.text(x, y, ln, size, False, fill, mono=mono)
        y += step
    return y


def fig1():
    c = Canvas(2000, 1200, "Where Cursor keeps its state: state.vscdb and its neighbours",
               "Tables described in docs/01-principles.md; transcript files are a separate, smaller copy", TAG)
    c.box(70, 180, 1180, 720, "blue")
    c.text(100, 200, "globalStorage/", 30, True, PAL["blue"][1], mono=True)
    c.box(110, 260, 1100, 600, "white")
    c.text(140, 280, "state.vscdb   (SQLite database)", 30, True, INK, mono=True)
    tables = [
        ("ItemTable", "small key/value workbench settings and caches", "gray"),
        ("cursorDiskKV", "large BLOB store (key TEXT, value BLOB): bubbles,\nagent KV, checkpoints, composer payloads", "orange"),
        ("composerHeaders", "composer / chat headers (thousands, not millions)", "teal"),
    ]
    y = 345
    for t, b, col in tables:
        c.box(150, y, 1020, 150 if "\n" in b else 120, col)
        c.text(175, y + 16, t, 28, True, PAL[col][1], mono=True)
        yy = y + 62
        for ln in b.split("\n"):
            c.text(175, yy, ln, 23, False, INK)
            yy += 34
        y += (170 if "\n" in b else 140)
    # side files
    c.lines_card(1310, 180, 620, 300, "Side files (WAL mode)", [
        "state.vscdb-wal",
        "   recent changes not yet in the main file",
        "state.vscdb-shm",
        "   shared-memory index for the WAL",
        "",
        "Keep them together with state.vscdb",
        "when you move the database aside."], "yellow", tsize=28, bsize=22)
    c.lines_card(1310, 520, 620, 380, "Transcript files on disk", [
        "~/.cursor/projects/**/",
        "   agent-transcripts/*.jsonl",
        "",
        "In the reported case: about 1015 files,",
        "about 728 MB, while state.vscdb was",
        "about 52 GB.",
        "",
        "A secondary copy, not a full UI index."], "green", tsize=28, bsize=22)
    c.text(1000, 950, "Default folders:  macOS  ~/Library/Application Support/Cursor/User/globalStorage/      Linux  ~/.config/Cursor/User/globalStorage/",
           22, False, MUTED, anchor="ma")
    c.text(1000, 990, "Windows  %APPDATA%/Cursor/User/globalStorage/  (Windows)   (set CURSOR_STATE_DB to point the script at the file)",
           22, False, MUTED, anchor="ma")
    c.card(70, 1030, 1860, 90, "", None, "gray")
    c.text(1000, 1058, "When cursorDiskKV holds millions of blobs, cold start, chat loading and Agent start-up can stall, even though the editor opens.",
           24, False, INK, anchor="ma")
    c.save(out("fig01_storage_and_tables.png"))


def fig2():
    c = Canvas(2000, 1180, "How scripts/diagnose.sh opens the database",
               "The script never writes to the database; the open mode depends on whether Cursor is running", TAG)
    c.card(700, 170, 600, 100, "./scripts/diagnose.sh", "finds the file, checks for sqlite3", "purple", tsize=30, bsize=23)
    c.diamond(1000, 380, 620, 170, "Is Cursor running?\nIs a -wal left over?".replace("\\n", "\n"), "yellow", size=24)
    c.arrow((1000, 270), (1000, 295))
    cases = [
        ("Cursor closed, no leftover -wal", ["opens  file:...?mode=ro&immutable=1", "SQLite creates no side files", "ignores any -wal file"], "green", 70),
        ("Cursor closed, -wal not empty", ["after a crash or force-quit", "uses  sqlite3 -readonly", "so changes still in -wal are counted"], "blue", 710),
        ("Cursor running", ["uses  sqlite3 -readonly", "SQLite may create or update", "state.vscdb-wal and -shm"], "orange", 1350),
    ]
    for t, ls, col, x in cases:
        c.box(x, 560, 580, 250, col)
        c.text(x + 290, 580, t, 26, True, PAL[col][1], anchor="ma")
        rows(c, x, 645, ls, 22, 40, center_w=580)
    c.elbow([(760, 440), (360, 440), (360, 555)])
    c.arrow((1000, 465), (1000, 555))
    c.elbow([(1240, 440), (1640, 440), (1640, 555)])
    c.lines_card(70, 850, 1860, 250, "What it prints", [
        "path and size of state.vscdb, -wal, -shm;   table list;   row counts of ItemTable, cursorDiskKV, composerHeaders;",
        "page_size, page_count, freelist_count and the freelist fraction;   optional count of agent-transcripts *.jsonl files.",
        "Override the mode with CURSOR_DIAG_OPEN=immutable or CURSOR_DIAG_OPEN=readonly.  Point at another file with CURSOR_STATE_DB.",
        "Without the sqlite3 CLI only file sizes are shown.  Quit Cursor first if you want exact numbers."], "gray", tsize=28, bsize=23)
    c.save(out("fig02_diagnose_open_modes.png"))


def fig3():
    c = Canvas(2000, 1120, "Size guide and the symptoms that look like a network fault",
               "Left: the personal rule of thumb in docs/02-how-to.md.  Right: docs/01-principles.md", TAG)
    c.text(70, 170, "state.vscdb size  ->  suggested action", 30, True, INK)
    guide = [
        ("< 2 GB", "Monitor", "green"),
        ("2-10 GB", "Export chats you need; consider GC;\nstart new chats instead of one endless thread", "yellow"),
        ("10-30 GB", "Clean up soon; free disk space\nbefore compacting", "orange"),
        ("> 30 GB", "Treat as an incident; if Cursor is unusable,\nmove the file aside (backup, never delete)", "red"),
    ]
    y = 230
    for s, a, col in guide:
        c.box(70, y, 880, 170, col)
        c.text(100, y + 60, s, 34, True, PAL[col][1])
        yy = y + 40 if "\n" in a else y + 62
        for ln in a.split("\n"):
            c.text(300, yy, ln, 23, False, INK)
            yy += 36
        y += 195
    c.text(1030, 170, "What you see  ->  local mechanism", 30, True, INK)
    sym = [
        ("Loading chats", "index / KV read on a huge DB"),
        ("Agent spins on 'hello'", "Agent path waiting on state"),
        ("Many relaunches fail, one works", "cache / init / lock timing on a huge DB"),
        ("Fast again after recovery", "luck + cache; size still abnormal"),
    ]
    y = 230
    for s, a in sym:
        c.box(1030, y, 900, 170, "blue")
        c.text(1060, y + 30, s, 27, True, PAL["blue"][1])
        c.text(1060, y + 90, a, 23, False, INK)
        y += 195
    c.text(1000, 1030, "The size guide is a personal rule of thumb from this repository, not guidance from Cursor.", 23, False, MUTED, anchor="ma")
    c.save(out("fig03_size_guide_and_symptoms.png"))


def fig4():
    c = Canvas(2000, 1200, "If Cursor is stuck: move the database aside, never delete it",
               "Emergency path in docs/02-how-to.md, section 2", TAG)
    steps = [
        ("1  Quit Cursor", "Cmd+Q, then check with\nps aux | grep -i '[C]ursor'", "gray"),
        ("2  Move aside", "state.vscdb with its -wal\nand -shm go into a new folder\nstate-vscdb-backup-<time>", "orange"),
        ("3  Start Cursor", "Cursor creates a new\nempty state.vscdb", "blue"),
        ("4  Test", "open a New Chat\nand send 'hello'", "teal"),
        ("5  Keep backup", "keep the backup folder until\nyou are sure nothing in it\nis needed", "green"),
    ]
    xs = [50, 440, 830, 1220, 1610]
    for (t, b, col), x in zip(steps, xs):
        c.box(x, 190, 340, 240, col)
        c.text(x + 170, 210, t, 28, True, PAL[col][1], anchor="ma")
        rows(c, x, 275, b.split("\n"), 21, 34, center_w=340)
    for x in xs[:-1]:
        c.arrow((x + 340, 310), (x + 388, 310))
    c.lines_card(50, 490, 930, 400, "Why the commands are safe to re-run", [
        "- mkdir without -p stops if the backup folder",
        "  already exists.",
        "- mv -n never overwrites an existing file.",
        "- If the folder cannot be opened, state.vscdb",
        "  is missing, or the backup folder cannot be",
        "  created, nothing is moved and an error is shown.",
        "- Nothing is deleted: mv, never rm."], "green", tsize=29, bsize=24)
    c.lines_card(1020, 490, 930, 400, "Checking the cause: the A/B test", [
        "- Same Mac, network, install, account, project;",
        "  only the DB file is swapped.",
        "- Fresh state.vscdb makes 'hello' instant:",
        "  the old DB is implicated.",
        "- Putting the old DB back and seeing a fast",
        "  start does not mean the old DB is healthy;",
        "  the failure can come and go."], "purple", tsize=29, bsize=24)
    c.card(50, 930, 1900, 180, "Reported case", "state.vscdb about 52 GB (Cursor 3.22.7). After the old file was moved aside and a new one created, 'hello' replies returned immediately.", "gray", tsize=29, bsize=24)
    c.save(out("fig04_emergency_recovery.png"))


def fig5():
    c = Canvas(2000, 1240, "Keeping history: preferred cleanup order, and what not to start with",
               "docs/02-how-to.md sections 3-5 and the GC measurements in the README", TAG)
    order = ["Quit Cursor", "Confirm agent-\ntranscripts exist", "Export Chat for\nanything precious", "Developer:\nDelete Old Chats...", "Developer:\nGC Agent KV Blobs", "Quit again,\nre-run diagnose.sh"]
    xs = [50 + i * 320 for i in range(6)]
    for i, (t, x) in enumerate(zip(order, xs)):
        col = "yellow" if i == 3 else "blue"
        c.box(x, 190, 280, 150, col)
        rows(c, x, 225 if "\n" in t else 245, t.split("\n"), 23, 36, center_w=280)
        if i < 5:
            c.arrow((x + 280, 265), (x + 318, 265))
    c.text(50, 360, "Yellow step: listed as the staff order; the repository says it was not tested locally.", 22, False, MUTED)
    c.lines_card(50, 420, 930, 420, "What GC did in the 52 GB case", [
        "- GC Agent KV Blobs removes orphaned KV;",
        "  live data still referenced by long or",
        "  self-forked chats stays.",
        "- It ran for over 1 hour.",
        "- The WAL peaked near 52 GB; free disk",
        "  dropped to about 18 GiB.",
        "- About 119 MiB (about 0.23%) was given back;",
        "  the file stayed about 52 GB."], "orange", tsize=29, bsize=24)
    c.lines_card(1020, 420, 930, 420, "Before compacting, and what to avoid", [
        "- Free disk about equal to the DB size,",
        "  up to twice that to be safe.",
        "- Rows are not bytes: about 98.4% of rows",
        "  were bubbleId / agentKv / checkpointId,",
        "  but bytes per class were not measured.",
        "- Do not start with SQL DELETE followed by",
        "  VACUUM: users report losing chats.",
        "- Redact secrets (for example --api-key)",
        "  before pasting ps output anywhere."], "red", tsize=29, bsize=24)
    c.lines_card(50, 880, 1900, 270, "Habits that slow growth (docs/03-daily-care.md)", [
        "- Prefer new chats for new tasks instead of one endless Agent thread.",
        "- Export anything you might need later before bulk cleanup.",
        "- Run GC Agent KV Blobs after deleting large chats, then fully quit.",
        "- Watch for sudden jumps in size: a few GB, into the teens, then tens of GB."], "green", tsize=29, bsize=24)
    c.save(out("fig05_cleanup_order_and_gc.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig1(); fig2(); fig3(); fig4(); fig5()
