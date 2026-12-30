# What changed in a real Codex session?

[README](../README.md) · [Selection rules](guide.md#selection-rules)

## Four chats on Windows

We opened four temporary Codex chats on Windows with one Playwright MCP server per chat using the [2.3.12 release](https://github.com/DZRWorks/codex-memory-guard/releases/tag/v2.3.12). With **24.72% of physical RAM available**, the watcher left all four workers alone. For the same process snapshot we supplied a **simulated reading of 10% available RAM**. We did not exhaust the machine's memory.

![Private working set of the idle worker and number of successful follow-up calls](../assets/four-chats.svg)

| Playwright worker | Before trim | After 60 seconds | After four calls |
| --- | ---: | ---: | ---: |
| Oldest, idle | 51.36 MiB | 0.47 MiB | 16.21 MiB |
| Second oldest, called seven seconds earlier | 52.62 MiB | 52.60 MiB | 53.93 MiB |
| Third, protected | 51.27 MiB | 51.24 MiB | 54.01 MiB |
| Newest, protected | 51.35 MiB | 51.32 MiB | 53.61 MiB |

Both older workers were over ten minutes old. CPU and I/O counters changed on the second one. Only the oldest received a Windows working-set trim. It returned to 14.28 MiB after the first call and was **35.15 MiB below its baseline** after the fourth. All 16 calls reached the original workers. Committed memory changed by 0.00 MiB at the trim.

These are private working sets for the individual Node processes. The test restricted trimming to the intended temporary worker and checked its identity. A working set measures resident pages. Allocations remain, and pages can return when a tool runs again. See the [earlier three-session run](#three-controlled-playwright-sessions) for measured first-call latency.

## One Windows PC over 21 hours and 49 minutes

With v2.3.4 running alongside ordinary Codex work, the desktop watcher recorded seven automatic cleanup cycles. **It trimmed 26 process working sets and stopped zero tools.** A process can appear in more than one cycle. The watcher used the real Windows memory counters and its default thresholds.

![Seven working-set reductions, from 18.82 to 250.90 MiB per cycle. Available system RAM rose in four cycles and fell in three.](../assets/windows-observation.svg)

| Cleanup | Processes trimmed | Private working set decrease (MiB) | System RAM available, change (MiB) |
| ---: | ---: | ---: | ---: |
| 1 | 5 | 250.90 | +2.41 |
| 2 | 4 | 167.95 | +15.50 |
| 3 | 5 | 247.20 | -43.18 |
| 4 | 4 | 205.18 | -68.53 |
| 5 | 4 | 206.74 | +6.41 |
| 6 | 3 | 154.85 | -1.91 |
| 7 | 1 | 18.82 | +44.84 |

The seven immediate reductions add up to **1,251.64 MiB**. Windows can load pages again when a tool resumes. Adding the drops tells us how much the working sets changed across these events. It cannot tell us how much RAM stayed available.

Other applications were running. System-wide available RAM rose four times and fell three times during the same measurements. These observations cannot establish a system-wide memory gain or a speedup. Only aggregate counts and memory deltas are included here.

## Three controlled Playwright sessions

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

## Repeat check with v2.3.5

We ran a second check with three fresh Codex sessions and real Playwright MCP servers. This time the test supplied a **simulated available RAM value of 10%** to exercise the pressure threshold without exhausting the host. It used real elapsed time, activity counters, process identities, Windows working-set requests and tool calls. Only the oldest test process could receive a trim.

The first three observations at 11, 245 and 425 seconds made no change. At 605 seconds the oldest process used **51.04 MiB** of private working set. Commit did not change during the trim.

| Measurement (MiB) | Oldest | Middle | Newest |
| --- | ---: | ---: | ---: |
| First sample after the trim | 0.01 | 51.31 | 50.76 |
| One minute later | 0.02 | 51.36 | 50.80 |
| After one tool call | 13.85 | 52.73 | 52.43 |
| After three more calls | 15.53 | 53.32 | 53.45 |

All three original servers still answered. On the oldest one the discovery and call pair took 354 ms at baseline, 825 ms on first reuse and 256–296 ms on the next three runs. The other two had unusually slow baseline calls (1,619 and 1,266 ms). This run verifies continued connectivity. It cannot isolate the source of the latency difference.

## Four chats with recent activity

Two older Playwright servers had both been running for more than ten minutes. What happened when one of them was used again? In this [Windows test with v2.3.8](https://github.com/DZRWorks/codex-memory-guard/releases/tag/v2.3.8), the second-oldest server handled a tool request seven seconds before the check. Its CPU and I/O counters changed. Auto Clean left it and the two newest workers alone. Only the oldest idle worker was trimmed.

![Private working sets for all four tools before and after Auto Clean](https://github.com/DZRWorks/codex-memory-guard/releases/download/v2.3.8/windows-four-chats.png)

The idle worker measured 51.13 MiB before trimming, 0.48 MiB one minute later and 16.32 MiB after four more calls. All 16 follow-up calls reached the original servers. Its committed memory was unchanged at the trim. This is one controlled run with four real Codex sessions. The test supplied a **simulated 10% available-memory reading**. Windows reported 25.78% available at that moment. The host was never forced into low memory.

## After four more tool calls

In a separate [v2.3.7 Windows test](https://github.com/DZRWorks/codex-memory-guard/releases/tag/v2.3.7), three Codex sessions ran real Playwright MCP servers. The test fed Auto Clean a simulated reading of 10% available RAM. Actual availability at the trim was 19.41%. The oldest process was 603.8 seconds old. Its private working set had already fallen from 73.71 to 51.21 MiB before Auto Clean took any action.

![Private working sets at startup, before and after trimming, and after one and four tool calls](https://github.com/DZRWorks/codex-memory-guard/releases/download/v2.3.7/windows-reuse.png)

Only the oldest server was trimmed. It measured 0.02 MiB one minute later, 13.84 MiB after one call and 15.85 MiB after four calls. The two untouched servers ended at 53.77 and 53.69 MiB. All twelve calls succeeded with the original processes. Committed memory did not change at the trim. This single observation measures working sets, without establishing a lasting change in system RAM.

## Separate test of automatic process exit

The optional multiplexer owns the child process it starts and can count attached clients. We attached two isolated clients to one local Playwright MCP server. With one client still connected after the idle timeout, the backend stayed alive and answered a ping and a list request for 25 tools. After the final disconnect the backend exited automatically. The next client received a fresh backend and discovered all 25 tools again.

The old process used 49.5 MiB of private working set and 56.9 MiB of commit just before disconnection. Its PID was gone 8.77 seconds later. The test used a 3-second timeout and a 10-second polling interval. The normal idle timeout is 600 seconds. This test used a disposable browser context. The desktop Auto Clean setting never switches tools to shared mode.

## Check your own machine

Run `python scripts/codex_memory_guard.py audit --share` for an aggregate baseline. After enabling the watcher, use `watch status --json` locally. Compare `last_cleanup.before_mib`, `after_mib`, `commit_delta_mib` and `available_delta_mib`. Try a harmless operation in an older chat to verify it still responds. Do not publish the detailed JSON.
