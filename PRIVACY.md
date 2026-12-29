# Codex Memory Guard privacy policy

This page describes the open-source software distributed at [DZRWorks/codex-memory-guard](https://github.com/DZRWorks/codex-memory-guard).

## Local processing

The memory monitor and audit commands run on the local machine. They do not require a service account or send diagnostics to the project maintainers. The plugin has no project telemetry endpoint. To identify related tools, it inspects process names, parent and child relationships, process identifiers, executable paths, command lines, start times, resource usage and the local Codex configuration. Windows Auto Clean also compares activity and verifies that selected processes belong to the current user and session.

The aggregate `audit --share` report omits tool names, arguments, environment values, paths and process IDs. A detailed local report or operating-system notification may expose identifiers. When using the skill in a conversation, the host may receive command results as part of that conversation. Review what you share and follow the host's data controls.

## Storage and removal

The desktop monitor stores a latest status snapshot, settings and local logs under the Codex profile's `memory-guard` directory. Logs rotate after approximately 1 MiB with one previous copy. Monitoring state may remain after the watcher stops. The optional startup setting creates a per-user Windows task and may also create a local shortcut and launcher. Configuration edits can leave timestamped backups. The optional local multiplexer stores launcher information and a local session token. Protect these files as you would the original configuration.

Settings, backups and local state persist until replaced or removed. To remove them, restore any shared launchers first, stop monitoring, disable the startup task and uninstall using the [guide](docs/guide.md). Then review and remove only this plugin's remaining local state and backups you no longer need.

## Other services

The optional multiplexer serves local clients on loopback. On the local connection, each bridge passes its working directory, default executable search path and a limited set of OS values such as home, temporary directories and locale. These values stay in memory. The bridge excludes settings explicitly configured for that tool. A configured PATH takes precedence. The daemon does not receive a copy of the bridge's full environment. Each backend gets a limited operating system environment and the explicit variables for that server. Keep servers needing forwarded credentials on a direct connection. Connected clients share the selected service's workspace and data. Package managers, Codex, GitHub and independently configured MCP servers may contact their own providers. Their terms and data policies apply separately.

A public GitHub issue is visible to others. If you choose to file one, the project receives what you include, subject to GitHub's retention and privacy controls. Do not include configuration, credentials or private logs. For privacy questions and private security reports see [support](SUPPORT.md).
