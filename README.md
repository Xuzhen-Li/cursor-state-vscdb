# cursor-state-vscdb

[中文](README.zh.md)

After a reboot, Cursor on my Mac got stuck on "Loading chats," and the Agent would not reply even to a simple `hello`. It looked like a network problem, but the real cause was local: Cursor's SQLite database file, `state.vscdb`, had grown to about 52 GB. Moving that file aside so Cursor could start a fresh one brought `hello` replies back right away.

This repository shares the full write-up of what happened, a read-only script that checks your own file without changing it, and the steps I used to get Cursor working again without losing old data.

## Check your own file

```bash
git clone https://github.com/Xuzhen-Li/cursor-state-vscdb.git
cd cursor-state-vscdb
./scripts/diagnose.sh
```

The script never modifies your database. It prints the file size, table row counts, and page and freelist counts. You need `bash` to run it, and the `sqlite3` CLI to see row and page counts (if `sqlite3` is not installed, the script only shows file sizes).

How the script opens the file depends on whether Cursor is currently running. It checks this with `pgrep`, and you can override the mode by setting `CURSOR_DIAG_OPEN=immutable` or `CURSOR_DIAG_OPEN=readonly`:

- When Cursor is closed and there is no leftover `state.vscdb-wal`, the script opens the file with `file:…?mode=ro&immutable=1`. SQLite does not create any extra side files. Because immutable mode ignores any `-wal` file, the numbers may be out of date if Cursor is actually still running.
- When Cursor is closed but `state.vscdb-wal` is not empty (which can happen after a crash or force-quit), the script runs `sqlite3 -readonly` so changes still sitting in the `-wal` file are included in the count, and it prints a note explaining why.
- When Cursor is running, the script runs `sqlite3 -readonly`. Because Cursor's database uses WAL mode, SQLite may create or update `state.vscdb-wal` and `state.vscdb-shm` next to it.

Default file locations checked automatically on macOS and Linux:

| System | Path |
|--------|------|
| macOS | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb` |
| Linux | `~/.config/Cursor/User/globalStorage/state.vscdb` |
| Windows | `%APPDATA%\Cursor\User\globalStorage\state.vscdb` (no default: set `CURSOR_STATE_DB`, also under WSL) |

If your file is somewhere else, point the script to it directly:

```bash
CURSOR_STATE_DB=/full/path/to/state.vscdb ./scripts/diagnose.sh
```

Quit Cursor first if you want exact numbers, since Cursor keeps writing to the file while it is open. After a normal quit, `-wal` is usually empty and no side files are created. After a crash, the script reads the leftover `-wal` file with `-readonly`, which may create `state.vscdb-shm`.

## If Cursor is stuck right now

If your file has grown to tens of GB and Cursor will not load chats, quit Cursor first, then move `state.vscdb` together with its `-wal` and `-shm` files into a backup folder. Do not delete them. Cursor will create a fresh empty file the next time you open it. You can find the exact commands in [How to](docs/02-how-to.md), section 2.

## What I measured

```text
state.vscdb           ≈ 52 GB (Cursor 3.22.7)
cursorDiskKV rows     2,731,416 → 2,731,751 after GC
freelist pages        2,208 → 186 after GC
A/B test              old DB moved aside → new DB → hello ≈ instant (old DB put back: also started fast that time; the failure comes and goes)
GC Agent KV Blobs     over 1 h; WAL peaked ≈ 52 GB; free disk dropped to ≈ 18 GiB
space given back      ≈ 119 MiB (≈ 0.23%); file still ≈ 52 GB
row types             ≈ 98.4% of rows are bubbleId / agentKv / checkpointId
agent-transcripts     ≈ 1015 files, ~728 MB
```

## Files

- The full case: [English](docs/CASE_STUDY.md), [中文原文（勿删勿砍）](docs/zh/CASE_STUDY.md)
- [Why a local file can look like a network fault](docs/01-principles.md)
- [How to check and recover](docs/02-how-to.md)
- [Weekly check](docs/03-daily-care.md)
- [Command list](docs/DIAGNOSTIC_COMMANDS.md)
- [Text to paste to an AI agent helping you](docs/AGENT_CONTEXT.md)
- [Forum threads and other tools](docs/RELATED.md)
- [What must not be cut from the case study](docs/PRESERVE.md)

Figures:

- [Storage layout](figures/schematic/storage-layout/preview.png): shows `state.vscdb` next to the transcript files
- [Recovery flow](figures/schematic/recovery-flow/preview.png): shows how to quit, move the file aside, start fresh, and then export or run GC if you want
- [Size compare](figures/charts/size-compare/preview.png): compares the database against transcripts, workspace, and cache (log scale)
- [KV shape](figures/charts/kv-shape/preview.png): shows row counts per table (log scale)

## License

MIT. Copyright (c) 2026 Xuzhen Li.
