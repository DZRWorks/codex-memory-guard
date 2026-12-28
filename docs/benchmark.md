# What changed in a real Codex session?

[README](../README.md) · [Selection rules](guide.md#selection-rules)

We tested Auto Clean with three temporary Codex threads on Windows. Each thread had its own local Playwright MCP process. The oldest process kept its connection after a working-set trim. Its first request after the trim was slower.

![Before trimming, after a minute idle and after the next request](../assets/auto-clean.svg)

## Memory

These are **private working sets** of the three Node processes, in MiB. Console helpers are excluded. The same process identities were checked throughout.

| Sample | Oldest server | Middle server | Newest server |
| --- | ---: | ---: | ---: |
| Immediately before the trim¹ | 51.52 | 51.30 | 51.40 |
| A minute later, still idle | 0.01 | 51.33 | 51.43 |
| After the next tool call | 14.03 | 52.69 | 52.83 |
| After three more calls | 15.98 | 54.05 | 53.95 |

¹ The oldest value is the watcher's pre-trim measurement. The two comparison values are from the nearest preceding sample, about four seconds earlier.

The oldest process had **90.90 MiB committed** before and after the trim. The change in available system RAM over the immediate measurement was **+0.36 MiB**. Other work was running on the machine. The system-wide delta cannot be attributed entirely to the trim.

## Responsiveness

Every check discovered 25 tools and successfully called `browser_close` in the isolated Playwright instance. Times include both the tool-list request and the tool call.

| Check | Oldest server | Middle server | Newest server |
| --- | ---: | ---: | ---: |
| Before the idle period | 254 ms | 249 ms | 254 ms |
| First call after trimming | 742 ms | 251 ms | 255 ms |
| Next three calls, range | 237–239 ms | 237–249 ms | 239–248 ms |
| After another minute idle without a new trim | 244 ms | 247 ms | 245 ms |

This is one run. The oldest server was always called first. Request order, the longer first idle period and browser startup could influence the result. Do not extrapolate the latency difference to other setups. Working-set trimming may introduce page faults on reuse. [Windows working sets](https://learn.microsoft.com/en-us/windows/win32/memory/working-set)

## Method

- Windows 10 build 19045, Python 3.14.6, Node 24.17.0, Codex app-server 0.177.4, Playwright MCP 0.0.88 and headless Chromium. No user chat or browser profile was opened for the fixture.
- One real app-server launched three identical stdio servers through three ephemeral threads. The harness scoped input to that tree and bound the owner check to the test host. A second guard restricted the trim call to the oldest test PID and creation time.
- The harness called the production watch cycle at process ages of approximately 342, 473 and 601 seconds. It supplied the isolated configuration and used the actual machine's memory counters. The normal age, pressure, inactivity, identity and two-newest protections stayed on. The first two checks made no change.
- Windows accepted one trim at 601 seconds. The two newer servers were controls. All three responded again. The test app-server and all its descendants exited at the end.
- These checks establish the behavior of one Auto Clean cycle. The desktop launch trigger, single-instance lock and exit handling were tested separately. Neither an unchanged PID nor a lower working set proves a system-wide speedup.

## Separate test of automatic process exit

The optional multiplexer owns the child process it starts and can count attached clients. We attached two isolated clients to one local Playwright MCP server. With one client still connected after the idle timeout, the backend stayed alive and answered a ping and a list request for 25 tools. After the final disconnect the backend exited automatically. The next client received a fresh backend and discovered all 25 tools again.

The old process used 49.5 MiB of private working set and 56.9 MiB of commit just before disconnection. Its PID was gone 8.77 seconds later. The test used a 3-second timeout and a 10-second polling interval. The normal idle timeout is 600 seconds. This test used a disposable browser context. The desktop Auto Clean setting never switches tools to shared mode.

## Check your own machine

Run `python scripts/codex_memory_guard.py audit --share` for an aggregate baseline. After enabling the watcher, use `watch status --json` locally. Compare `last_cleanup.before_mib`, `after_mib`, `commit_delta_mib` and `available_delta_mib`. Try a harmless operation in an older chat to verify it still responds. Do not publish the detailed JSON.
