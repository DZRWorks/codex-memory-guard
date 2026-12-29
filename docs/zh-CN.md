# Codex Memory Guard

在 Windows 内存紧张时，自动缩减闲置 MCP 工具占用的物理内存，保留 Codex 对话和工具连接。

[English README](../README.md) · [实测数据](benchmark.md) · [完整使用说明](guide.md)

## 快速使用

### 原生安装

安装 Git 和 Codex CLI 后执行

```shell
codex plugin marketplace add DZRWorks/codex-memory-guard
codex plugin add codex-memory-guard@dzrworks
```

在新的本地会话中输入“使用 Codex Memory Guard 只检查汇总内存占用，不做更改”。需要 Python 3.11 或更新版本。安装本身不会启动后台监测。要启用自动清理，可明确提出“使用已经安装的 Codex Memory Guard 启用桌面监测和自动清理，不终止进程”。

从个人版迁移时，先在旧版停止守护并关闭自启动，再从原生版开启。卸载前也要先从原安装位置关闭守护和启动任务，然后离开插件目录执行 `codex plugin remove codex-memory-guard@dzrworks`。[原生安装说明](guide.md#native-marketplace)

### ZIP 安装

需要 Windows 10 或 11、Windows 打包版 Codex 桌面应用和 Python 3.11 以上版本。下载并解压[最新版本](https://github.com/DZRWorks/codex-memory-guard/releases/latest)，在有 `scripts` 目录的位置打开普通终端。只查看汇总占用可运行

```shell
python scripts/codex_memory_guard.py audit --share
```

如需随 Codex 启动并允许自动清理，运行

```shell
python scripts/codex_memory_guard.py install --auto-clean
```

Windows 注册启动任务时可能要求管理员确认。之后从原入口打开 Codex，双击 `status.cmd`，检查 `Watchdog Running` 和 `Auto Clean`。守护进程以普通权限运行，随桌面主进程退出。旧版用户请先看[升级说明](guide.md#upgrading)。

## 会怎样清理

每三分钟检查一次。在可用物理内存低于 15% 时，只处理同一个后端下重复启动的、能确认来源的工具。保留最新两组，跳过启动不足 10 分钟、有 CPU 或读写活动、带浏览器或未知子进程的组。每轮最多选择三组，总预算为 256 MiB 私有工作集。自动模式不会结束进程。

一次三会话测试中，旧进程私有工作集从 51.52 MiB 降至一分钟后的 0.01 MiB，再次调用后回升到 14.03 MiB。三组工具均能继续使用。提交内存没有减少，首次复用可能变慢。不能把工作集降幅当成整机实际多出来的可用内存。

需要减少进程数量时，可另外选择[共享后端](guide.md#share-one-local-tool-between-clients)。共享后端在客户端全部断开且空闲达到十分钟后会自动退出。它只适合各会话可以共享数据的工具。默认不会改动现有连接方式。

[单机日常使用记录](benchmark.md#one-windows-pc-over-21-hours-and-49-minutes)覆盖约 21 小时 49 分钟。2.3.4 版在实际内存压力下清理了 7 次，共处理 26 个进程次，未结束工具进程。各次私有工作集即时降幅合计 1,251.64 MiB。同期整机可用内存 4 次上升、3 次下降，持续节省量尚不确定。

可选的共享模式只接受来自对应会话的一次回复。如果多个会话都有未完成的调用、无法确认接收者，插件会向工具返回错误。需要同时进行交互的工具适合分别运行。

从 2.3.6 起，Linux 和 macOS 的汇总报告使用 `rss_gb` 表示驻留内存，`virtual_size_gb` 表示虚拟地址空间，`duplicate_rss_mb` 表示重复工具的驻留内存。读取报告的脚本要按平台选择字段。共享模式会隔离不同会话的进度。若更新了启动配置，先让现有会话正常断开，再连接新的工具实例。

请在工具实际运行的项目里预览 `doctor`。如果项目声明了自己的命令、工作区或本地同名包，插件会保留 `npx` 的查找方式。多个项目共用一份配置时，建议保留原来的启动命令。

共享服务只继承必要的系统变量，每个工具独立加载自己的启动配置。依赖 `env_vars` 转发变量的工具应继续直接运行。旧版已经接管的工具可以先预览 `mux disable <工具名>`，确认后再用 `--apply` 恢复原启动方式。不要为了共享而把密钥写进配置文件。

从 2.3.7 起，原生安装新建的共享配置会跟随同一插件市场的升级。插件被禁用、找不到版本或存在多个版本时，启动器会停止。旧配置保留原路径。迁移时先预览并应用 `mux disable <工具名>`，再从新版预览并应用 `mux enable <工具名>`。

个人版卸载时会等待属于该安装的默认监控退出，不会停止另一份安装的监控。如果旧版缺少归属记录，请先运行 `watch stop`。使用独立状态目录的手动监控需先运行 `watch --state-dir <原目录> stop`。

个人安装版卸载前会检查是否仍有工具依赖将要删除的启动脚本。恢复共享工具时使用原来的配置和状态目录。如果启动命令已被手动修改，插件会保留改动并跳过该项。

共享模式下，工具未确认取消时，插件会拦截来源不明的交互提示。待其他工作完成后，下一次调用会提示会话重置并断开所有相关连接。请重连并恢复必要状态后再试，已取消的操作不会重放。只有确认工具可以从空状态重新启动时，才在注册时使用 `mux enable <工具名> --stateless`，先预览再加 `--apply`。浏览器等有状态工具建议直接启动。

共享工具沿用启动时的实际工作目录。心跳由共享进程直接回复。资源更新只会发送给订阅该地址的会话，最后一个订阅者退订或断开后才会取消上游订阅。已有订阅时，即使选择了无状态模式，也需要重新连接才能恢复会话。

共享启动器会记录实际状态目录，避免工具自己的主目录设置导致连接失败。工作目录或环境变量修改后，正在使用的连接保留原进程。旧连接全部断开后，新连接才使用修改后的设置。

新建共享配置使用隔离模式启动 Python 桥接脚本，原服务仍可使用自己的 Python 环境。要更新旧配置，请在原配置和状态目录中恢复原启动器后重新启用共享。

## 提醒与关闭

Windows 提醒覆盖内存压力、自动清理、请求失败和异常大进程。同一类提醒两小时内只请求一次。`shown` 表示系统确认展示，`submitted` 表示系统已接收请求。最近提醒和清理结果可在 `watch status` 查看。

仅关闭自动清理时运行第一行。需要停止守护或取消自启动时再运行对应命令。

```shell
python scripts/codex_memory_guard.py watch auto-clean disable
python scripts/codex_memory_guard.py watch stop
python scripts/codex_memory_guard.py watch autostart disable
```

手动的 `reap --apply` 会结束进程，可能影响仍在使用的对话。指定 `--servers` 时必须填写至少一个区分大小写的配置名。仅按关键词识别的进程组只用于诊断。程序会在 Windows 上核对整组进程的启动命令、创建时间、用户和进程树。无法确认身份时会跳过整组，其他平台保留诊断和预览功能。反馈问题时只分享 `audit --share` 汇总数据，配置、日志和详细状态请保留在本机。
