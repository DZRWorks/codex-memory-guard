# Contributing

A useful report explains what you were doing, what you expected and what changed. Include the operating system, Codex version, plugin version, whether Auto Clean was on, and whether a previously opened chat could still use its tools.

## Share only aggregate diagnostics

```shell
python scripts/codex_memory_guard.py --version
python scripts/codex_memory_guard.py audit --share
```

Review the output before posting. Keep detailed audits, process lists, configuration, environment variables, paths, backups, credentials, browser state and conversation data private. For security issues, use [private vulnerability reporting](https://github.com/DZRWorks/codex-memory-guard/security/advisories/new).

## Test a change

```shell
python -B -m unittest discover -s tests -v
```

Keep a fix focused. Include a regression test when the behavior can be reproduced. Use isolated clients for live tests. A process count or an estimated cleanup size alone cannot demonstrate improvement. Check connectivity after the change and distinguish working set, commit and available memory. Mention the test scope and any platform-specific tests that did not run.
