# cursor-state-vscdb: illustrated beginner's guide

[中文](README.zh.md)

All figures in this folder are **schematics / teaching diagrams** drawn by the Python scripts in [`scripts/`](scripts/). Where a figure shows a number, it is one of the measurements reported in this repository's README and docs. The figures add no new measurements.

## 1. What is this repository?

It is a write-up of one incident: after a reboot, Cursor hung on "Loading chats" and the Agent did not reply to a plain `hello`. The cause was not the network. Cursor's local SQLite database, `state.vscdb`, had grown to about 52 GB. Moving that file aside so Cursor could create a fresh one restored replies immediately.

The repository also has [`scripts/diagnose.sh`](../../scripts/diagnose.sh), which inspects your own file without writing to the database, and step-by-step recovery notes.

Terms used below:

- **SQLite**: a database stored in a single file.
- **WAL** (write-ahead log): a side file, `state.vscdb-wal`, holding recent changes not yet written into the main file. `state.vscdb-shm` is its shared-memory index.
- **Page**: the fixed-size block SQLite uses inside the file. File size is about `page_count × page_size`.
- **Freelist**: pages freed by deletions but not yet returned to the disk.
- **GC** (garbage collection): here, the command `Developer: GC Agent KV Blobs`, which removes orphaned KV entries.

## 2. What is inside state.vscdb?

![Storage and tables](fig01_storage_and_tables.png)

**Figure 1.** `state.vscdb` sits in the `globalStorage` folder, next to its `-wal` and `-shm` side files. Three tables are described in the case: `ItemTable` (small settings and caches), `cursorDiskKV` (a large BLOB store for bubbles, agent KV, checkpoints and composer payloads) and `composerHeaders` (chat headers). Transcript files under ``/.cursor/projects` are a separate, smaller copy: in the reported case about 1015 files and about 728 MB, while the database was about 52 GB.

## 3. Checking your own file safely

![Diagnose open modes](fig02_diagnose_open_modes.png)

**Figure 2.** `./scripts/diagnose.sh` never writes to the database. How it opens the file depends on the situation:

- Cursor closed and no leftover `-wal`: opened as `file:...?mode=ro&immutable=1`; SQLite creates no side files.
- Cursor closed but `-wal` is not empty (after a crash or force-quit): opened with `sqlite3 -readonly`, so changes still in the `-wal` are counted.
- Cursor running: opened with `sqlite3 -readonly`; SQLite may create or update the `-wal` and `-shm` side files.

It prints the path, sizes, table list, row counts, page counts and the freelist fraction. Quit Cursor first if you want exact numbers.

## 4. Size guide and misleading symptoms

![Size guide and symptoms](fig03_size_guide_and_symptoms.png)

**Figure 3.** Left: the repository's personal rule of thumb, from under 2 GB (monitor) to over 30 GB (treat as an incident). Right: symptoms that look like a network fault, with the local explanation given in the docs. The size guide is not guidance from Cursor.

## 5. If Cursor is stuck right now

![Emergency recovery](fig04_emergency_recovery.png)

**Figure 4.** Quit Cursor, move `state.vscdb` with its `-wal` and `-shm` into a new timestamped backup folder, start Cursor, and test with `hello` in a New Chat. The commands use `mv`, never `rm`, and are written so that a second run cannot overwrite an earlier backup. Keep the backup folder until you are sure nothing in it is needed.

## 6. Keeping history

![Cleanup order and GC](fig05_cleanup_order_and_gc.png)

**Figure 5.** The preferred order keeps history: quit, confirm transcripts exist, export precious chats, delete old chats, run GC, quit again and re-run the diagnosis. In the 52 GB case GC ran for over an hour, the WAL peaked near 52 GB, and only about 119 MiB (about 0.23%) was given back. Do not start with SQL `DELETE` followed by `VACUUM`; users report losing chats that way. Free disk space about equal to the database size before compacting.

## 7. Reproducing the figures

```bash
cd figures/verified_20261224
python3 scripts/generate_figures.py            # needs Python 3 and Pillow; uses Noto Sans CJK and DejaVu Sans Mono
```

The script writes the five PNG files into `figures/verified_20261224/` and refuses to overwrite existing files. If the files already exist, give another output folder as the first argument. Licences and SHA-256 checksums are listed in [`FIGURE_ATTRIBUTION_20261224.md`](../../FIGURE_ATTRIBUTION_20261224.md).
