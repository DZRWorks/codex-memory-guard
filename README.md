<p align="center"><img src="plugins/codex-memory-guard/assets/icon.svg" width="72" alt=""></p>

<h1 align="center">Codex Memory Guard</h1>

<p align="center"><strong>Trim RAM used by idle MCP servers on Windows without closing your Codex chats.</strong></p>

<p align="center">
  <a href="https://github.com/DZRWorks/codex-memory-guard/releases/latest"><img src="https://img.shields.io/github/v/release/DZRWorks/codex-memory-guard?label=release&color=00795d" alt="Latest release"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.11%2B-336b99" alt="Python 3.11 or later"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-485564" alt="MIT License"></a>
</p>

<p align="center">
  <a href="https://github.com/DZRWorks/codex-memory-guard/releases/latest"><strong>Download</strong></a> ·
  <a href="#quick-start">Setup</a> ·
  <a href="docs/benchmark.md">Results</a> ·
  <a href="docs/guide.md">Guide</a> ·
  <a href="docs/zh-CN.md">中文</a>
</p>

If you open several Codex conversations, you may end up with several copies of the same local tool. An old Playwright process can still serve a chat. **Auto Clean keeps the process alive** and asks Windows to reduce its working set when available RAM is low.

<p align="center">
<a href="docs/benchmark.md"><picture><source media="(max-width: 600px)" srcset="assets/auto-clean-compact.svg"><img src="assets/auto-clean.svg" alt="One Windows test. Private working set fell from 51.52 MiB to 0.01 MiB after a minute idle and reached 14.03 MiB after one tool call. All three servers responded."></picture></a>
</p>

In this [three-session test](docs/benchmark.md#three-controlled-playwright-sessions), the first call after trimming took **742 ms** versus **254 ms** before. Pages can return on demand. The process kept its allocations, and system-wide available RAM did not rise by the full working-set reduction.

[Which tools does Auto Clean skip?](docs/benchmark.md#four-chats-with-recent-activity) In a controlled four-chat test, the worker used seven seconds earlier stayed untouched. All 16 follow-up calls succeeded.

**What happens during daily use?** On [one Windows PC over nearly 22 hours](docs/benchmark.md#one-windows-pc-over-21-hours-and-49-minutes), Auto Clean ran seven times and stopped zero tools. The measured working-set decrease ranged from 18.82 to 250.90 MiB per cleanup. Available system RAM rose in four of those seven checks.

## Quick start

### Native Codex installation

Install from the public DZRWorks marketplace with the Codex CLI and Git.

```shell
codex plugin marketplace add DZRWorks/codex-memory-guard
codex plugin add codex-memory-guard@dzrworks
```

In a new local Codex conversation, ask **“Use Codex Memory Guard to show an aggregate memory report. Do not change anything.”** The audit uses Python 3.11+ and its standard library. No API key or separate account is needed.

For optional Windows monitoring, ask **“Use the installed Codex Memory Guard to enable desktop monitoring and Auto Clean. Keep process termination off.”** This is a separate opt-in. [Native setup, updates and removal](docs/guide.md#native-marketplace)

### Standalone ZIP and personal install

**Windows 10 or 11 · Python 3.11+ · No packages to install**

[Download the ZIP](https://github.com/DZRWorks/codex-memory-guard/releases/download/v2.3.13/codex-memory-guard-2.3.13.zip), extract it, then open a terminal in the folder containing `scripts`. See what your tools use before changing anything.

```shell
python scripts/codex_memory_guard.py audit --share
```

To run Auto Clean whenever you open the packaged Codex desktop app, run this once **from a regular terminal**.

```shell
python scripts/codex_memory_guard.py install --auto-clean
```

Windows may ask you to approve the launch task. Open Codex as usual, then double-click **`status.cmd`**. Look for `Watchdog Running: True` and `Auto Clean: on`. The first sample is observational. Subsequent checks run every three minutes.

**Seeing duplicates but no cleanup?** Open `status.cmd` to see the available RAM and [why groups were skipped](docs/guide.md#alerts-and-status). A group can include a busy browser even when its launcher looks idle.

Already using the 2.1 desktop watcher? [Upgrade instructions](docs/guide.md#upgrading) explain how to reload the new code and enable trimming. For a read-only monitor, [skip Auto Clean](docs/guide.md#monitor-only).

## What Auto Clean touches

| Condition | Behavior |
| --- | --- |
| At least 15% of RAM available | Measure only. |
| Several copies of a configured tool | Keep the two newest identical launches under each Codex backend. |
| An older copy has been running for at least 10 minutes | Compare CPU, I/O, process identities and children across checks. |
| Less than 15% available and checks pass | Ask Windows to trim idle Node or Python workers. Measure the change. |
| A browser, an unknown child or an activity change appears | Skip that group. |

It handles at most **three groups** and **256 MiB of sampled private working sets** per check. A group gets a one-hour cooldown within the same watcher session. The desktop watcher never terminates processes. [How selection works](docs/guide.md#selection-rules)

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
