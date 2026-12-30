<p align="center"><img src="plugins/codex-memory-guard/assets/icon.svg" width="68" alt=""></p>

<h1 align="center">Codex RAM Guard</h1>

<p align="center"><strong>Find duplicate MCP servers and trim idle RAM on Windows without closing your Codex chats.</strong></p>

<p align="center">
  <a href="#native-codex-installation"><strong>Install in Codex</strong></a> ·
  <a href="https://github.com/DZRWorks/codex-memory-guard/releases/latest">Download ZIP</a> ·
  <a href="docs/benchmark.md#four-chats-on-windows">Test results</a> ·
  <a href="docs/guide.md">Guide</a> ·
  <a href="docs/zh-CN.md">中文</a>
</p>

Open several Codex chats with Playwright and you may see several copies of `node.exe` in Task Manager. Which ones can you safely trim? **Codex RAM Guard** checks which tools are still busy, protects recent copies and reports why it skipped a process.

<p align="center">
  <a href="docs/benchmark.md#four-chats-on-windows"><picture><source media="(max-width: 600px)" srcset="assets/four-chats-compact.svg"><img src="assets/four-chats.svg" width="960" alt="Four real Codex chats on Windows. With a simulated low-memory signal, one idle Playwright worker fell from 51.36 MiB to 0.47 MiB after a minute, then reached 16.21 MiB after four calls. All 16 follow-up calls succeeded."></picture></a>
</p>

In this [four-chat test](docs/benchmark.md#four-chats-on-windows), a tool used seven seconds earlier stayed untouched. Windows can load pages back on demand. The first call after a trim can be slower, and a smaller working set does not guarantee more free RAM system-wide.

## Quick start

### Native Codex installation

With the Codex CLI, Git and Python 3.11 or later, run

```shell
codex plugin marketplace add DZRWorks/codex-memory-guard
codex plugin add codex-memory-guard@dzrworks
```

Then start a new local chat and ask

> Use Codex RAM Guard to show how much RAM duplicate MCP servers use. Give me aggregate numbers only. Leave my settings and processes alone.

**Start with a read-only audit.** Installing the plugin starts no monitor and changes no tool launchers. The audit runs locally on Windows, Linux and macOS using Python's standard library. No API key is required.

**Formerly Codex Memory Guard.** The repository and plugin ID stay `codex-memory-guard`. [Update an existing installation](docs/guide.md#upgrading) without adding a second copy.

### Enable Windows Auto Clean

For the packaged Windows desktop app, ask in Codex

> Use Codex RAM Guard to enable desktop monitoring and Auto Clean. Keep process termination off.

Windows may prompt once to register the launch task. The watcher runs without elevation, starts with Codex and exits with the desktop process. [Monitor without trimming](docs/guide.md#monitor-only) or [check what the watcher skipped](docs/guide.md#alerts-and-status).

### Standalone ZIP and personal install

[Download the ZIP](https://github.com/DZRWorks/codex-memory-guard/releases/download/v2.3.13/codex-memory-guard-2.3.13.zip), extract it, then open a regular terminal in the folder containing `scripts`. To see an aggregate report without changing settings, run

```shell
python scripts/codex_memory_guard.py audit --share
```

For a personal install with monitoring and Auto Clean, run this once on Windows

```shell
python scripts/codex_memory_guard.py install --auto-clean
```

Open Codex as usual, then double-click **`status.cmd`**. The first check measures activity. Later checks run every three minutes.

## What Auto Clean touches

| Condition | Behavior |
| --- | --- |
| At least 15% of RAM available | Measure only. |
| Several copies of a configured tool | Keep the two newest identical launches under each Codex backend. |
| An older copy has been running for at least 10 minutes | Compare CPU, I/O, process identities and children across checks. |
| Less than 15% available and checks pass | Ask Windows to trim idle Node or Python workers. Measure the change. |
| A browser, an unknown child or an activity change appears | Skip that group. |

Auto Clean handles at most **three groups** and **256 MiB of sampled private working sets** per check. A group gets a one-hour cooldown within the same watcher session. The desktop watcher never terminates processes. [How selection works](docs/guide.md#selection-rules)

[In nearly 22 hours on one Windows PC](docs/benchmark.md#one-windows-pc-over-21-hours-and-49-minutes), Auto Clean ran seven times and stopped zero tools. Each cleanup trimmed 18.82–250.90 MiB of private working sets. Available system RAM increased in four of the seven checks.

**Need fewer processes?** The optional [shared backend](docs/guide.md#share-one-local-tool-between-clients) can run one compatible tool for several chats. On Windows, start `mux daemon` in a separate terminal first. Otherwise each Codex chat keeps its own tool. After the last client leaves, the daemon can stop its own idle worker even if it keeps logging. Auto Clean requires no shared backend.

## Turn it off

```shell
python scripts/codex_memory_guard.py watch auto-clean disable
```

This keeps monitoring on. To stop the current watcher and remove the launch trigger, see [Stop or uninstall](docs/guide.md#stop-or-uninstall).

## Local by design

- The monitor uses the Python standard library. No telemetry or cloud account is required.
- `audit --share` prints aggregate numbers. Local logs, detailed reports and configuration can identify your tools. Keep them private.
- **Manual process termination is separate.** The advanced `reap --apply` command can disconnect a live chat. [Review the risks first](docs/guide.md#manual-process-cleanup).

## More

[Report an issue](https://github.com/DZRWorks/codex-memory-guard/issues/new) · [Contribute](CONTRIBUTING.md) · [Changes](CHANGELOG.md) · [Privacy](PRIVACY.md) · [Terms](TERMS.md) · [Support](SUPPORT.md) · [MIT license](LICENSE)

Independent project. Not affiliated with or endorsed by OpenAI.
