# cursor-state-vscdb

[English](README.md)

我的 Mac 重启后，Cursor 一直卡在「Loading chats」，Agent 连最简单的 `hello` 都不回复。表面上看像是网络出了问题，其实原因在本地：Cursor 的 SQLite 数据库文件 `state.vscdb` 已经涨到了约 52 GB。把这个文件移走，让 Cursor 重新建一个新的数据库后，`hello` 马上就能正常回复了。

本仓库整理了这次排查的完整经过、一个只读不写的检查脚本，以及在不丢失旧数据的前提下让 Cursor 恢复正常的方法。

## 检查你自己的文件

```bash
git clone https://github.com/Xuzhen-Li/cursor-state-vscdb.git
cd cursor-state-vscdb
./scripts/diagnose.sh
```

这个脚本不会往数据库里写入任何内容，只会输出文件大小、各表行数、总页数和空闲页数。运行它需要 `bash`；如果要统计行数和页数，电脑上还需要有 `sqlite3` 命令（没有的话就只显示文件大小）。

脚本打开文件的方式取决于 Cursor 当前有没有在运行。它会用 `pgrep` 自动判断，你也可以通过设置 `CURSOR_DIAG_OPEN=immutable` 或 `CURSOR_DIAG_OPEN=readonly` 来手动指定：

- 当 Cursor 已经退出，且没有残留的 `state.vscdb-wal` 时，脚本会以 `file:…?mode=ro&immutable=1` 打开，SQLite 不会生成任何附属文件。因为 immutable 模式会忽略 `-wal` 文件，如果 Cursor 其实还在后台运行，看到的数字可能会偏旧。
- 当 Cursor 已经退出，但 `state.vscdb-wal` 里还有内容（程序崩溃或强制退出后常见这种情况）时，脚本会改用 `sqlite3 -readonly`，把 `-wal` 里还没合并的改动一起算进去，并告诉你为什么选了这个模式。
- 当 Cursor 正在运行时，脚本会用 `sqlite3 -readonly` 打开。由于 Cursor 的数据库采用 WAL 模式，SQLite 可能会在同目录下新建或更新 `state.vscdb-wal` 和 `state.vscdb-shm`。

脚本在 macOS 和 Linux 上会自动查找默认路径：

| 系统 | 路径 |
|------|------|
| macOS | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb` |
| Linux | `~/.config/Cursor/User/globalStorage/state.vscdb` |
| Windows | `%APPDATA%\Cursor\User\globalStorage\state.vscdb`（无默认值，需设置 `CURSOR_STATE_DB`，WSL 下同样适用） |

如果你的文件放在别的位置，可以这样指定路径：

```bash
CURSOR_STATE_DB=/完整路径/state.vscdb ./scripts/diagnose.sh
```

想要最准确的数字，建议先退出 Cursor，因为它在运行时会不停往文件里写数据。正常退出后，`-wal` 通常是空的，也不会产生附属文件；如果之前发生过崩溃，脚本会用 `-readonly` 去读残留的 `-wal`，这时可能会生成 `state.vscdb-shm`。

## Cursor 现在就卡住了怎么办

如果文件已经涨到几十 GB，而且 Cursor 打不开聊天记录，请先退出 Cursor，再把 `state.vscdb` 连同同目录下的 `-wal` 和 `-shm` 文件一起移到备份文件夹里，千万不要直接删除。下次打开 Cursor 时，它会自动新建一个空文件。具体操作命令可以看 [怎么做](docs/02-how-to.md) 第 2 节。

## 实测数据

```text
state.vscdb           ≈ 52 GB (Cursor 3.22.7)
cursorDiskKV 行数     2,731,416 → GC 后 2,731,751
空闲页 freelist       2,208 → GC 后 186
A/B 对照              移走旧库 → 新库 → hello 几乎立刻回复（放回旧库：那次也很快启动；故障是间歇性的）
GC Agent KV Blobs     超过 1 小时；WAL 峰值 ≈ 52 GB；剩余磁盘降到 ≈ 18 GiB
回收空间              ≈ 119 MiB（≈ 0.23%）；文件仍 ≈ 52 GB
行类型                ≈ 98.4% 的行是 bubbleId / agentKv / checkpointId
agent-transcripts     ≈ 1015 个文件，约 728 MB
```

## 文件

- 完整案例：[English](docs/CASE_STUDY.md)、[中文原文（勿删勿砍）](docs/zh/CASE_STUDY.md)
- [为什么本地文件会像网络故障](docs/01-principles.md)
- [怎么检查、怎么恢复](docs/02-how-to.md)
- [每周检查](docs/03-daily-care.md)
- [命令清单](docs/DIAGNOSTIC_COMMANDS.md)
- [可以直接贴给 AI 助手的说明](docs/AGENT_CONTEXT.md)
- [论坛帖子和其他工具](docs/RELATED.md)
- [案例里哪些内容不能删](docs/PRESERVE.md)

图：

- [Storage layout](figures/schematic/storage-layout/preview.png)：展示 `state.vscdb` 和 transcript 文件的位置关系
- [Recovery flow](figures/schematic/recovery-flow/preview.png)：展示退出、移走文件、重新开始，以及后续按需导出或 GC 的流程
- [Size compare](figures/charts/size-compare/preview.png)：对比数据库与 transcripts、workspace、cache 的体积大小（对数坐标）
- [KV shape](figures/charts/kv-shape/preview.png)：展示各表的行数分布（对数坐标）

## 许可证

MIT。Copyright (c) 2026 Xuzhen Li。
