# Codex RAM Guard user guide

[Quick start](../README.md#quick-start) · [Measured results](benchmark.md) · [中文](zh-CN.md)

The examples use Python 3.11 or newer. Run Python commands from the plugin folder. The automatic desktop features are for the packaged Windows Codex desktop app. CLI audits are also available on macOS and Linux. On macOS and Linux, `audit --share` reports resident memory in `rss_gb`, virtual address space in `virtual_size_gb`, and duplicate RSS in `duplicate_rss_mb`. Shared pages can be counted in more than one process. An untouched virtual reservation can be large while using very little RAM. From 2.3.6 onward, POSIX exports omit the Windows private working set and process commit fields. Update scripts that assumed those keys exist on every platform.

## Native marketplace

Codex RAM Guard was previously called Codex Memory Guard. The plugin ID, command and folder names remain `codex-memory-guard`. Existing Windows task and shortcut names may still say **Codex Memory Guard**. Keep the existing registration when upgrading.

Install the full plugin with Codex and Git. The marketplace name is `dzrworks`. Use Python 3.11 or later.

```shell
codex plugin marketplace add DZRWorks/codex-memory-guard
codex plugin add codex-memory-guard@dzrworks
codex plugin list --marketplace dzrworks --json
```

Alternatively add `DZRWorks/codex-memory-guard` under **Add plugin marketplace** in the desktop app, then install **Codex RAM Guard** from **DZRWorks**. The marketplace install alone runs no watcher, changes no MCP launchers and performs no cleanup.

In a new local chat, ask **“Use Codex RAM Guard to report aggregate memory usage only.”** The skill runs the bundled script. If a tool reports a missing executable, make sure Python 3.11+ is on the host PATH. Install the plugin bundle, not a detached copy of SKILL.md.

### Opt into Windows monitoring

Ask **“Use the installed Codex RAM Guard to enable desktop monitoring and Auto Clean. Do not terminate any processes.”** Or run these commands from the installed plugin folder in a regular terminal. For v2.3.13 the default Windows folder is `%USERPROFILE%\.codex\plugins\cache\dzrworks\codex-memory-guard\2.3.13`. With a custom profile, use the same path under `CODEX_HOME` instead of `~/.codex`.

```shell
python scripts/codex_memory_guard.py watch autostart enable
python scripts/codex_memory_guard.py watch auto-clean enable
python scripts/codex_memory_guard.py watch autostart status
```

Open Codex from its regular launcher. Check `watch status` for a current PID and sample. For monitoring only, leave Auto Clean disabled. You can also run `watch desktop --no-notify` in a regular foreground terminal while the app is open, without registering a launch task. This terminal session ends when the desktop process exits.

If the Windows scheduler command cannot read the task, the plugin asks Task Scheduler for the same task through Windows Script Host. A failed read does not authorize a new registration.

Windows autostart uses the default state directory for the selected Codex profile. The CLI rejects `--state-dir` with `autostart` to avoid silently monitoring the wrong folder. For a separate manual session, run `python scripts/codex_memory_guard.py watch --state-dir DIR desktop` and use the same `DIR` with `watch --state-dir DIR status`.

### Upgrades and removal

The Windows trigger uses a stable launcher in the profile's memory-guard directory. It resolves the enabled installation from that specific marketplace on each launch. It will not switch to another marketplace when a plugin is disabled, removed or ambiguous. For an update, stop the watcher, refresh the marketplace in Codex, reinstall the plugin and verify its version. Rerun `watch autostart enable` from the updated bundle to refresh the launcher when needed.

Keep just one desktop trigger. When moving from the personal install, stop the old watcher and disable its launch task from the personal copy before enabling the native one. A native install can run audits alongside an existing personal install without changing its activation.

For removal, turn off Auto Clean, stop the watcher and remove its launch task **from the copy that enabled it** using the [stop commands](#stop-or-uninstall). Then leave the installed folder and run

```shell
codex plugin remove codex-memory-guard@dzrworks
```

Use the exact source identity displayed by Codex if installed from another marketplace. The personal CLI uninstaller is only for personal installations. A plugin removal alone can leave a dormant launch task, preferences, logs and backups on disk.

## Monitor only

For a one-time inspection, run `python scripts/codex_memory_guard.py audit`. For a personal plugin that follows Codex Desktop, use these commands in a regular Windows terminal.

```shell
python scripts/codex_memory_guard.py install
python scripts/codex_memory_guard.py watch autostart enable
python scripts/codex_memory_guard.py watch auto-clean disable
```

Open Codex as usual. Look for a running PID, a desktop PID and a recent measurement with `python scripts/codex_memory_guard.py watch status`. To allow idle working-set trimming, use `python scripts/codex_memory_guard.py watch auto-clean enable`. This takes effect on the next cycle. The setting persists across restarts.

A skill-only install does not automatically enable monitoring. For both monitoring and trimming on a new installation, use `python scripts/codex_memory_guard.py install --auto-clean`.

## Upgrading

1. Finish any work that depends on a manually shared MCP backend. If you used the 1.x multiplexer, restore the previous launchers with the old version first.
2. Run `python scripts/codex_memory_guard.py watch stop` **from the old version** if a watcher is running. Back up custom changes in your local plugin directory.
3. Extract the new release in a separate folder. From that folder run `python scripts/codex_memory_guard.py install --auto-clean`, or use the monitor-only steps above.
4. Open the original Codex launcher again. Check `watch status`. If a running chat still shows the old skill, start a new chat to load the updated instructions.

When replacing an installed personal folder, the installer keeps the previous copy beside it with a `.cmg-backup-` suffix. Use a normal extracted release directory. A source checkout containing `.git` or a folder without a matching manifest will not be overwritten.

## Selection rules

The Windows desktop watcher takes a snapshot at launch and repeats every 180 seconds. Auto Clean uses only the backend attached to that desktop. A matching local configuration is required. The current implementation targets Node and Python processes launched directly or through recognized wrappers.

1. Group identical root commands by backend, executable and configured server. Preserve the two most recent starts, including ties.
2. Skip groups with missing launch information, protected processes, unknown children, more than eight processes, or no eligible runtime with at least 16 MiB of private working set.
3. Require a root age of at least 600 seconds and unchanged process identities, cumulative CPU time and read/write counters across observations 120–420 seconds apart. A gap after sleep restarts observation.
4. Require less than 15% of physical RAM available. Recheck the group before each batch. Verify the current user, desktop session, non-elevated identity and process creation time on the handle used for the trim.
5. Request [EmptyWorkingSet](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-emptyworkingset) for the selected runtimes. Limit one cycle to three groups and 256 MiB of sampled private working sets. The in-memory cooldown is one hour per group. Restarting the watcher resets its history.
6. Measure only surviving instances with matching creation times. Compare the private working set, committed bytes and change in available system RAM separately.

The operation leaves the process and its connections in place. Returning to a tool may fault pages back in and make its first call slower. Windows may keep pages in a transition state. A smaller [working set](https://learn.microsoft.com/en-us/windows/win32/memory/working-set) cannot be treated as an equal increase in free system memory. This feature does not fix allocation leaks or reduce the number of tools.

## Alerts and status

Open `status.cmd` from the release or run the commands below. The dashboard reports the last sample. Run it again to refresh.

```shell
python scripts/codex_memory_guard.py watch status
python scripts/codex_memory_guard.py watch status --json
python scripts/codex_memory_guard.py watch autostart status
python scripts/codex_memory_guard.py watch auto-clean status
```

With Auto Clean on, read **Available RAM** first. The watcher only requests a trim below 15% available physical RAM. **Tool groups** counts older copies and reports how many passed the first checks. **Skipped groups** counts one reason per excluded group.

| Reason | What the watcher found |
| --- | --- |
| Unsupported or unverified | The launcher, configuration, timing or desktop owner could not be verified. |
| Recent copies | The group is among the two newest identical launches for its backend. |
| Protected or complex | A protected tool, large process tree, browser, unknown child or missing process information rules out the group. |
| Below 16 MiB | No supported worker in the group meets the private working set minimum. |
| Unavailable activity counters | The watcher could not confirm I/O activity for every member. |

Passing these checks still requires sufficient age, inactivity, a final review of the live processes and available budget. A candidate count alone cannot predict how much memory Windows will make available.

The desktop watcher requests a Windows notification for memory pressure with duplicate groups, a cleanup, a rejected cleanup, or an unusually large renderer or app server. Cooldown is two hours per alert category for each watcher lifetime. The renderer threshold is 1,536 MiB and the app-server threshold is 768 MiB. Aggregate tree warnings are also recorded in the status file.

| Result | Meaning |
| --- | --- |
| `shown` | The shell reported displaying the notification. It cannot confirm that someone read it. |
| `submitted` | The shell accepted the request. No display confirmation arrived within a second. |
| `cooldown` | A similar alert was recently requested. The previous one is in `last_alert`. |
| `failed` | Windows did not accept the request. Check `watch status` directly. |
| `observing` or `no_eligible_groups` | No changes on this pass. Wait for another sample, the age threshold or a quiet group. |
| `enough_memory` | The watcher is monitoring. Current memory pressure does not warrant trimming. |
| `memory_unavailable` | No reliable positive memory reading was available. The watcher skipped the trim. |

Status and rotating logs are stored locally under `~/.codex/memory-guard/`. A past sample can remain after shutdown. Match its PID to the current watcher and check its timestamp. Notifications may be hidden by your Windows settings.

## Windows launch behavior

The installer uses a per-user [Task Scheduler event trigger](https://learn.microsoft.com/en-us/windows/win32/taskschd/eventtrigger-subscription) on AppModel-Runtime Admin event 201 for Codex. Windows may ask for approval when registering or removing the task. Run setup from a normal terminal. The watcher refuses elevated automatic execution. The [built-in Administrator exception](https://learn.microsoft.com/en-us/windows/win32/taskschd/taskschedulerschema-runlevel-principaltype-element) requires the existing Explorer shell to open a user shortcut. Task Scheduler then tracks only the Explorer handoff. On the test machine that handoff returned 1 even with a live watcher. Use the PID and most recent cycle to verify.

The watcher follows the desktop main process and exits when it ends. Closing a window may leave Codex running in the tray. A stand-alone CLI session cannot start the desktop watcher. The monitor does not change the original Codex launcher. A task or event trigger disabled in Task Scheduler stays disabled. You can still remove it from the matching installation. After moving Python, use the same plugin copy to disable the old task, then explicitly enable a new one. Removal recognizes a prior pythonw.exe path only with a matching task identity and launcher arguments. Status and startup still require the current interpreter.

## Stop or uninstall

```shell
python scripts/codex_memory_guard.py watch auto-clean disable
python scripts/codex_memory_guard.py watch stop
python scripts/codex_memory_guard.py watch autostart disable
```

Personal uninstall asks the monitor in the default state directory to exit and checks that it has stopped before removing its runtime. It leaves a monitor from another installation running. For an older watcher without ownership information, run `watch stop` from the original profile first. For a manual watcher with a custom state directory, run `watch --state-dir <directory> stop` using that directory before removal.

To remove installed plugin files and registration, run `python scripts/codex_memory_guard.py uninstall` from a separate extracted release. Restore custom `mux` mappings before uninstalling. Personal uninstall checks the active configuration and profiles recorded in the default sharing registry. It refuses removal while a tool in those profiles depends on this copy. If you used a custom state directory with an alternate configuration, restore those mappings separately. Run `python scripts/codex_memory_guard.py mux disable` for a preview and use `mux disable <server> --apply` with the original configuration and state directory to restore the selected launcher. Check for skipped entries. Changing a launcher by hand or choosing a different configuration prevents automatic restoration over those edits. Local logs and existing backups may remain on disk.

## Manual process cleanup

```shell
python scripts/codex_memory_guard.py reap
python scripts/codex_memory_guard.py reap --servers example
```

The preview estimates what would be targeted by a separate termination command. It can include idle processes serving open chats, and it does not use the tighter Auto Clean filters. The optional `--servers` filter takes one or more exact, case-sensitive configuration keys. Omitting it considers every eligible server. Only an unambiguous, enabled root launch with matching arguments is eligible. Heuristic labels are for diagnostics only. Only if you know the affected tools are no longer in use, run `python scripts/codex_memory_guard.py reap --servers example --apply`. This can terminate an entire child tree. Short CPU probes cannot prove a session has ended.

Applying termination requires verified Windows process handles for the entire group. The guard checks the process tree, creation times, current session, non-elevated owner and CPU readings before acting. It skips the group on a mismatch. On platforms without these checks, the audit and preview remain available and the guard skips termination.

The legacy `watch start` command starts a stand-alone monitor independent of Codex. `watch start --apply` authorizes repeated process termination. Keep it separate from the desktop watcher. Both use the same single-instance lock by default. Stop one before changing modes.

## Launchers and diagnostics

Use `doctor` to inspect configured launchers. A versioned npx command is eligible for a direct launcher only when a cached package has the same name and exact version. Floating tags such as `@latest`, version ranges, explicit `--package` selections, non-JavaScript executables and ambiguous binaries stay on npx. Run the preview in the project that starts the server. Project-declared executables, workspaces, local package copies, `.npmrc`, `node_modules/.bin` or `--no-install` keep the original npm launcher. If the same configuration serves different projects, keep npx so each can select its own tool. The configuration editor checks that unrelated settings are unchanged before writing. For a linked configuration file, the editor updates the resolved target and leaves a backup next to the requested configuration path. `doctor --fix-npx` rewrites eligible launcher commands with a local configuration backup. Inspect the preview first. Prefix each command with `python scripts/codex_memory_guard.py`.

## Share a report

```sh
python scripts/codex_memory_guard.py audit --share
```

The share report contains the plugin version, process and tool-group counts, and aggregate memory sizes. Detailed local reports can identify tools by name and process ID. Keep raw configuration, backups, logs and multiplexer state on your machine.

The plugin has no telemetry endpoint. The audit, cleanup preview and share report run locally. Optional package installation through npm and the tools you configure can contact their own services. When you send a report to a chat or post it to GitHub, you choose its destination.

## Share one local tool between clients

The optional multiplexer counts its own attached clients. Concurrent clients use one daemon per state directory. A stop request needs an authenticated response. If that fails, the command leaves the saved state and any process occupying the recorded PID alone. By default the daemon can stop its own shared worker ten minutes after the last client leaves. It checks about every ten seconds. Background logs, pings and automatic replies do not restart that timer. A connected client keeps the worker alive even when the chat is quiet. Reconnecting after cleanup starts a new worker. If a worker fails to stop, the other checks continue. `mux status` reports the number of failed idle checks in this daemon session and the latest error category. The desktop watcher does not have an equivalent client count for unrelated processes, so it does not close them.

If a tool asks a chat for input, the multiplexer routes the request to the only identifiable caller. It accepts one reply from that client. If two chats have outstanding calls and the recipient is ambiguous, the tool gets an error. Use an independent server for tools that need concurrent interactive prompts.

When a client disconnects, the multiplexer asks the server to cancel only that client's unfinished calls. Shared initialization can finish for the other clients. A cancelled request cannot complete a new call. Until the tool confirms completion, the multiplexer rejects prompts with no clear owner. If a new call arrives while other work is active, wait until that work has finished. When the backend is idle but the cancellation is still unconfirmed, the next call reports a session reset and all attached clients disconnect. Reconnect and restore any required state before retrying. The cancelled action is never replayed. Cancellation cannot undo work already performed.

For a service that can safely start empty, explicitly choose `mux enable sample-tools --stateless` when registering it. Preview first, then repeat with `--apply`. Only that setting allows a transparent restart and a new handshake before the next unsent call. An active resource subscription still requires reconnection. Keep browsers and other tools with session state on their own connections.

The bridge keeps the directory selected by the host, including when a server uses a relative working directory. Heartbeats get a direct reply. The first successful response to a workspace roots query, or an earlier change notification, establishes the workspace owner. Concurrent initial queries stay on the first connection while the response is pending. An error or cancellation alone does not establish ownership. If another client announces a change or the established owner disconnects, the shared transport closes. This does not isolate one client's files from another client of the same tool. Use separate tool connections for independent workspaces. For MCP resource subscriptions, the first subscriber opens the upstream subscription. Only the initiating client may answer a prompt about an in-flight subscription. Other subscribers share the final result. Updates go only to subscribers of that URI. The last unsubscribe or disconnect releases it. If a conflicting change is still waiting for a server response, retry after it finishes. Cancelling or leaving a shared subscription does not transfer its private prompts to the remaining subscribers. The last waiter leaving a pending change sends one cancellation to the tool. If it does not confirm completion, the same session reset policy applies. When the tool cannot accept a client notification, the transport closes so clients can reconnect with current settings.

New registrations use isolated Python mode for the bridge. A server can still receive its own Python environment. To update an older bridge or change the restart setting, restore and re-enable the server with the original profile and state directory.

Starting in 2.3.7, a new native mapping uses a small launcher in `$CODEX_HOME/memory-guard`. It looks for one enabled copy in the original marketplace after each upgrade. If the plugin is disabled, missing or ambiguous, the launcher stops without guessing a version. Older mappings keep their original path. To migrate them, preview `mux disable <server>`, restore with `--apply`, then preview and apply `mux enable <server>` from the new installation. Use the original profile and state directory throughout.

A personal upgrade can retain several cache directories. The personal installer records its chosen version in `memory-guard/personal-runtime.txt` and refreshes its managed bridge. The bridge checks the selected manifest and script before launching. Other marketplaces still require a unique cache version. If your personal upgrade stops because another file occupies a managed path, inspect the conflict locally. Do not remove arbitrary cache directories.

Clients can share a handshake only when their requested protocol version and capabilities agree. An incompatible client gets an initialization error and disconnects. It needs a separate tool connection. This check applies while a handshake is in flight and after it has been cached.

Applying a launcher change takes a registry lock and a profile lock. Other writers wait up to 12 seconds for each lock. A timeout leaves the existing mapping intact. Lock files can remain on disk after the operating system releases the locks. A missing registry means there are no saved mappings. An unreadable, linked or malformed registry blocks changes. Restore the existing registry or its access before editing mappings.

Progress tokens are local to each request. Concurrent clients can use the same token without seeing one another's progress. A slow tool or client has its own bounded queue. If the tool cannot accept more data, requests can fail and be retried later. The queue reserves space for callback replies, cancellation and initialization. If even the reserve is exhausted, the transport closes so clients can reconnect.

The daemon starts with a small set of operating system variables. Each backend reads only its own explicit `env` settings on launch. On Linux and macOS, lowercase `path` is independent of the executable search variable `PATH`. npm interprets its own `npm_config_` prefix case-insensitively, so a tool declaring npm configuration stays on the original npx launcher. Arbitrary shell variables are not inherited. Servers using `env_vars` for credential forwarding stay on their original transport. If an older version wrapped one, restore it with `mux disable <server> --apply` after reviewing the preview. Do not copy secrets into configuration to enable sharing. The bridge supplies its own working directory and executable search path over loopback. These defaults stay in memory, and explicit server settings take precedence. Use separate servers for different workspaces.

When you change a registered launcher, disconnect existing clients before attaching with the new settings. An active session keeps its original process. The next connection reloads changes to the registration, environment or working directory once it is idle. A new connection cannot reuse a busy process with different settings. New bridges remember the absolute state directory, including the default, so a tool’s own home settings cannot redirect them. An explicit server PATH or working directory takes precedence over any direct npx optimization.

The shared backend runs in a private Windows job or POSIX process group. Stopping the backend also stops children that stay in its job or group. On Linux with procfs and pidfd support, shutdown can additionally track same-user descendants of the live launcher that left the group but still hold the backend's stdout pipe. A detached process that cannot be verified may outlive the group. This behavior applies only to tools started through the optional multiplexer.

The audit includes running shared workers confirmed by both the local daemon and the process snapshot. It counts each worker once, including after the first bridge exits. On Windows a standalone daemon can be outside the Codex process tree. If its command line is missing, the audit checks the registered process only after verifying the account and creation time. Use `audit --state-dir <directory>` if you chose a custom state location. If the daemon is unavailable, the report can only follow the visible Codex tree. Extra roots identified by this check are for reporting only.

Use this only for stateless services where all clients should see the same data. Sharing a browser, a project-specific tool or a service with private credentials can expose one client's state to another. The local daemon has a separate lifecycle. Review the preview and restore the original mappings before uninstalling.

For clients that should use the same server, workspace and credentials, the optional multiplexer can keep one stdio process running. Connected clients share backend state and may receive backend notifications. Give separate processes to clients that need separate account, browser or workspace state.

**Windows Codex users:** open an ordinary terminal outside Codex and start the multiplexer before opening the chats that will share the tool. Leave this terminal open while sharing.

```sh
python scripts/codex_memory_guard.py mux daemon
```

Windows can terminate processes launched by a chat when that chat closes. If no independent daemon is available, a Windows Codex bridge starts a private tool for that chat. It does not start a shared service owned by the first chat. Private mode preserves access for other chats but uses more than one process. Auto Clean works without a multiplexer.

Use a second terminal to preview the change and apply it to a compatible tool. Open the clients, then check the reported client count. A registered name alone does not prove the tool is shared.

```sh
python scripts/codex_memory_guard.py mux enable sample-tools
python scripts/codex_memory_guard.py mux enable sample-tools --apply
python scripts/codex_memory_guard.py mux status
```

Each bridge supplies its own limited OS environment, including home and temporary directories. A tool's explicit settings take precedence. Separate Codex instances can add different temporary executable paths. The daemon refuses to reuse a busy worker if the launch environments differ. Only share when the two processes can safely use the same explicit tool PATH and working directory. Keep other tools separate.

After disconnecting the clients, stop the independent daemon when finished. To undo sharing, review and restore the original launcher.

```sh
python scripts/codex_memory_guard.py mux stop
python scripts/codex_memory_guard.py mux disable sample-tools
python scripts/codex_memory_guard.py mux disable sample-tools --apply
```

Applying a change saves the original launcher locally so it can be restored. The daemon listens on loopback. The registry can contain original arguments, and the daemon state contains a local access token. New mappings read environment values from the Codex configuration when the backend starts. Store state and configuration backups in a directory private to your OS account. On Windows, newly created private files inherit the directory's access controls.
