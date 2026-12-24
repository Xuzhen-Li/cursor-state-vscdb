# cursor-state-vscdb：零基础图解指南

[English](README.md)

本文件夹中的所有图都是**教学示意图**，由 [`scripts/`](scripts/) 里的 Python 脚本绘制。图中出现的数字都来自本仓库 README 和文档中报告的测量结果，图本身没有新增测量。

## 1. 这个仓库是什么？

这是一次故障的完整记录：重启后，Cursor 卡在“Loading chats”，Agent 对一句普通的 `hello` 也没有回应。原因不在网络，而是 Cursor 本地的 SQLite 数据库 `state.vscdb` 已经涨到约 52 GB。把这个文件移走、让 Cursor 新建一个空文件后，`hello` 立刻得到回复。

仓库还提供 [`scripts/diagnose.sh`](../../scripts/diagnose.sh)，它在不写入数据库的前提下检查你自己的文件；另外还有分步的恢复说明。

下文会用到的术语：

- **SQLite**：把整个数据库存在一个文件里的数据库。
- **WAL**（write-ahead log，预写日志）：附属文件 `state.vscdb-wal`，保存还没写进主文件的最近改动。`state.vscdb-shm` 是它的共享内存索引。
- **页**（page）：SQLite 在文件内部使用的固定大小数据块。文件大小约为 `page_count × page_size`。
- **空闲页列表**（freelist）：删除数据后空出来、但还没还给磁盘的页。
- **GC**（垃圾回收）：这里指命令 `Developer: GC Agent KV Blobs`，用来清除已经没有引用的 KV 条目。

## 2. state.vscdb 里有什么？

![存储与表](fig01_storage_and_tables.png)

**图 1.** `state.vscdb` 位于 `globalStorage` 文件夹，旁边是 `-wal` 和 `-shm` 两个附属文件。案例中描述了三张表：`ItemTable`（小型设置和缓存）、`cursorDiskKV`（存放气泡、agent KV、检查点和 composer 内容的大型 BLOB 存储）、`composerHeaders`（聊天标题信息）。``/.cursor/projects` 下的 transcript 文件是另一份较小的副本：在报告的案例中约 1015 个文件、约 728 MB，而数据库约 52 GB。

## 3. 安全地检查自己的文件

![诊断打开模式](fig02_diagnose_open_modes.png)

**图 2.** `./scripts/diagnose.sh` 从不写入数据库。它怎样打开文件，取决于当时的情况：

- Cursor 已关闭，且没有遗留 `-wal`：以 `file:...?mode=ro&immutable=1` 打开，SQLite 不创建附属文件。
- Cursor 已关闭，但 `-wal` 不为空（崩溃或强制退出之后）：用 `sqlite3 -readonly` 打开，这样仍留在 `-wal` 里的改动也会被计入。
- Cursor 正在运行：用 `sqlite3 -readonly` 打开；SQLite 可能创建或更新 `-wal` 和 `-shm` 附属文件。

脚本会打印路径、大小、表列表、行数、页数和空闲页比例。想要准确数字，请先退出 Cursor。

## 4. 大小参考与容易误判的症状

![大小参考与症状](fig03_size_guide_and_symptoms.png)

**图 3.** 左边是仓库作者自己的经验参考：小于 2 GB 时观察，超过 30 GB 时当作故障处理。右边是看起来像网络故障的症状，以及文档给出的本地原因。这个大小参考不是 Cursor 官方的建议。

## 5. 如果 Cursor 现在就卡住了

![紧急恢复](fig04_emergency_recovery.png)

**图 4.** 退出 Cursor，把 `state.vscdb` 连同 `-wal` 和 `-shm` 移进一个带时间戳的新备份文件夹，启动 Cursor，在 New Chat 里发送 `hello` 测试。命令用的是 `mv`，从不用 `rm`，并且写法保证第二次运行不会覆盖之前的备份。在确定备份里没有需要的内容之前，请保留备份文件夹。

## 6. 尽量保留历史

![清理顺序与 GC](fig05_cleanup_order_and_gc.png)

**图 5.** 推荐的顺序尽量保留历史：退出、确认 transcript 存在、导出重要聊天、删除旧聊天、运行 GC、再次退出并重新诊断。在 52 GB 的案例中，GC 运行了一个多小时，WAL 一度接近 52 GB，最后只释放了约 119 MiB（约 0.23%）。不要一开始就用 SQL `DELETE` 再接 `VACUUM`，有用户报告这样会丢失聊天。压缩之前，先留出大约相当于数据库大小的空闲磁盘空间。

## 7. 复现这些图

```bash
cd figures/verified_20261224
python3 scripts/generate_figures.py            # 需要 Python 3 和 Pillow；字体用 Noto Sans CJK 和 DejaVu Sans Mono
```

脚本把 5 张 PNG 写入 `figures/verified_20261224/`，不会覆盖已有文件。如果文件已存在，可以把另一个输出文件夹作为第一个参数传入。许可和 SHA-256 校验值见 [`FIGURE_ATTRIBUTION_20261224.md`](../../FIGURE_ATTRIBUTION_20261224.md)。
