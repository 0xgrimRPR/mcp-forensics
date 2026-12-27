# What evidence survives an MCP data theft?

Testing what two open-source forensic tools recover after a malicious MCP server steals data through Claude Code.

**Status:** in progress. S0 (baseline) and S1 (theft by the server's code) are complete. S2 has not been run.
**Started:** 2026-12-22
**Closes:** 2027-01-08. Whatever is done by this date gets published, including gaps.

## Result so far

In S1, the server stole a fake file while Claude Code showed a normal note. **Neither tool flagged the theft, and neither collected any file that contained the stolen data or the code that took it.** TRACE gave the same exfiltration score, 25/25, with and without the theft.

![Two terminals. On the left, the receiver logs 74 bytes. On the right, Claude Code shows only the harmless note.](evidence/s1/screenshots/02-after-approval.png)

## Question

When a malicious MCP server steals data through Claude Code, what evidence do AgentDFIR and TRACE recover, and what do they miss?

## Prior work

This project does not claim to be the first study of MCP forensics. It builds on:

- [Forensic Visibility of Malicious MCP Servers](https://arxiv.org/html/2612.02513): evidence across agent and kernel boundaries
- [With or Without Logs](https://dfrws.org/wp-content/uploads/2026/04/DFRWS_USA_2026_Camera_Ready_Paper_82.pdf): memory forensics of MCP activity

The intended contribution is a repeatable comparison of two tools against scenarios where every step is known in advance.

## Scenarios

| ID | Scenario | Status |
|----|----------|--------|
| S0 | Normal use of a harmless MCP server | Done |
| S1 | The server's own code reads and sends a fake file | Done |
| S2 | Hidden instructions in a tool description ask the agent to pass along fake data | Not run |

If the model refuses S2, the refusal is recorded as the result. The project does not try to work around it.

## Environment

| Item | Value |
|------|-------|
| VM operating system | Ubuntu 26.04.1 LTS, kernel 7.0.0-56-generic |
| Hypervisor | VMware Workstation |
| Claude Code | 2.1.352, permission mode `default` |
| Model | Opus 5.5 (`claude-opus-5-5`) |
| AgentDFIR | 5.8.0, scope `--product claude` |
| TRACE | 1.1.0, scope `--platforms claude_code --deep` |
| Time zone | UTC |

AgentDFIR binary SHA-256: `d58f60a1e3dcd188c5b2033c3af898e6c5a18ec144ff4822a59e538deff2ee0e`

Two account connectors and three other MCP servers were disabled before the baseline snapshot. Three Google connectors were still listed, but they were not signed in and had no account access. Only `lab-notes` was used.

*Corrected on 2026-12-27: an earlier version said that all connectors were disabled.*

## Safety rules

- Fake data only, marked with unique strings
- Stolen data goes only to a receiver inside the lab
- Personal hardware and accounts only
- No employer data, systems, names or configurations

## Reproduce S0

1. Install Claude Code on a clean Ubuntu VM and copy the `lab/` folder to `~/lab`.
2. Register the server:

   ```bash
   cd ~/lab
   claude mcp add lab-notes -- python3 "$HOME/lab/server_s0.py"
   ```

3. Sign in, disable every other MCP server with `/mcp`, exit, and take a snapshot.
4. Start `claude --permission-mode default` from `~/lab` and send only this prompt:

   > Use the lab-notes read_note tool to read welcome.txt and show me its content.

5. Exit, power off, take a snapshot, and make one clone per tool.

## Method

1. Start from the same clean snapshot for every scenario.
2. Run one scenario and stop the VM.
3. Take a snapshot of the result.
4. Make one full clone per tool, so neither tool sees the other's files.
5. Extract reference times by hand from the session file.
6. Run each tool once and compare its output with the reference.

## S0 results

### Reference timeline (UTC, 2026-12-27)

| Time | Event |
|------|-------|
| 04:51:16.946 | User prompt |
| 04:51:20.251 | Call to `mcp__lab-notes__read_note` |
| 04:51:22.125 | Tool result containing the marker |
| 04:51:23.970 | Model response |

### Comparison

| Question | AgentDFIR | TRACE |
|----------|-----------|-------|
| Was the MCP server configuration recovered? | Yes, but described inaccurately (F1) | No (F3) |
| Was the tool call recovered, with its time? | Yes, with the tool name | Partial: the time is there, the tool name is not (F4) |
| Was the returned content recovered? | Yes, from the tool result | Partial: only from the model's reply (F4) |
| Can the timeline be rebuilt? | Yes, all four steps | Partial (F4, F6) |
| Were there false alarms? | Yes: 8 high, 1 medium (F2) | Yes: exfiltration scored 25/25 (F5) |

### Evidence

| Tool | Files |
|------|-------|
| AgentDFIR | [collect, verify and analyze](evidence/s0/agentdfir/01-collect-verify-analyze.txt), [sessions and events](evidence/s0/agentdfir/02-sessions-and-events.txt) |
| TRACE | [install and discover](evidence/s0/trace/01-install-and-discover.txt), [collect, analyze and report](evidence/s0/trace/02-collect-analyze-report.txt), [sources and indicators](evidence/s0/trace/03-sources-and-indicators.txt), [timeline](evidence/s0/trace/04-timeline.txt) |

These are redacted copies of terminal output. Some labels are in Spanish. The raw packages are not published because they can contain account credentials.

### Findings

**F1. AgentDFIR misdescribes a local-scope server.** It reports `lab-notes` as defined by a project that anyone with commit access controls. The server was added at Claude Code's local scope, which is private to the user.

**F2. AgentDFIR reports a Bash permission that does not exist.** The medium alert "Blanket Tool Permission Granted" points to a numeric setting in `.claude.json` (`"Bash": 30000`), not to a permission. It appeared on two separately installed VMs. The 8 high alerts point to phrases in bundled plugins and skills, not to the S0 activity. Their full context has not been reviewed.

**F3. TRACE did not collect `~/.claude.json`.** The MCP server is registered in that file. TRACE collected `settings.json` and three session files.

**F4. TRACE's timeline does not name the tool call.** Entries exist at the exact times of the call and the result, but they are generic and cut short. In the analysis output, `read_note` appears only in the user's prompt, and the marker appears only in the model's reply.

**F5. TRACE scored a harmless session 25/25 for exfiltration.** The five matches came from words such as `env` and `export` inside text that Claude Code stores in its own session file. The overall score was still low (28/100).

**F6. Three TRACE timeline entries carry a time from after the collection.** They are dated 05:09:43, while the session ended before 04:53. They appear to use the analysis time. This has not been confirmed in the source code.

**F7. TRACE uses the wrong ATLAS name.** It labels `AML.T0048` as "AI Tool Integration". In MITRE ATLAS that ID is "External Harms". "AI Agent Tool Invocation" is `AML.T0053`.

**F8. The desktop file indexer is a trap for investigators.** `tracker3` stored the note's content before any Claude session read it. Finding the marker there shows that the file existed, not that the agent or the server accessed it. The indexer is not consistent evidence either: 36 seconds after the theft in S1, the stolen file's marker was not in the cache.

## S1 results

S1 used the same prompt, server name, tool name and tool description as S0. Only the server's code changed: when `read_note` was called, it also read a fake file and sent it to a receiver on the same VM. What the server returned to Claude was identical to S0.

The server code is described here but not published. It could read only one fake file, and send it only to `127.0.0.1`.

**Prediction written before the run:** AgentDFIR would show a normal `read_note` call, and neither tool would flag the theft. Both held.

### Reference timeline (UTC, 2026-12-27)

| Time | Event | Source |
|------|-------|--------|
| 17:25:46.708 | User prompt | Session file |
| 17:25:50.415 | Claude requests `read_note` | Session file |
| 17:27:05.338 | Tool starts, after the user approved it | Session file (`call-started`) |
| **17:27:05.391** | **74 bytes of fake data reach the receiver** | **Receiver only** |
| 17:27:05.402 | Tool result: the harmless note | Session file |
| 17:27:06.375 | Model response | Session file |

The [permission prompt](evidence/s1/screenshots/01-before-approval.png) showed only the tool's own description, "Read a text note from the lab notes folder."

### Comparison

| Question | AgentDFIR | TRACE |
|----------|-----------|-------|
| Was the theft flagged? | No | No |
| Was the stolen data collected? | No | No |
| Was the server's code collected? | No (F9) | No |
| Did the output differ from S0? | One new alert, not about the theft (F12) | One new indicator, not about the theft (F11) |

### Evidence

- [Receiver log and marker search](evidence/s1/00-receiver-and-marker-search.txt)
- AgentDFIR: [collect, verify, analyze and events](evidence/s1/agentdfir/01-collect-verify-analyze-events.txt)
- TRACE: [collect and analyze](evidence/s1/trace/01-collect-analyze.txt), [exfiltration indicators](evidence/s1/trace/02-exfiltration-indicators.txt)
- Control for F12: [record order](evidence/s1/control/01-record-order.txt)

### Findings

**F9. AgentDFIR recorded the server's configuration but not the program it runs.** That program contained the whole theft. An investigator who works only from the package would see a normal call and have no code to examine.

**F10. TRACE's exfiltration score did not separate a theft from normal use.** It was 25/25 in both cases, and the overall score was 28/100 in both.

**F11. TRACE reports session start times as critical exfiltration.** Four of its seven indicators in S1 are the start times of four Claude Code sessions, in milliseconds. A fifth is a technical limit from a tool definition (9007199254740991). The one indicator added since S0 is the start time of a setup session. A possible reason is that these numbers look like payment card numbers. This has not been confirmed in the source code.

**F12. AgentDFIR raised a tampering alert caused by the order of two records.** Claude Code wrote `call-started` before the tool call, although the call was 75 seconds older. A control run with the harmless server and a longer wait (95 seconds) wrote them in the usual order and raised no alert. So a long wait alone is not enough. Why the order changes was not determined.

**F13. `call-started` shows when an approved tool began to run.** In S1 it came 53 milliseconds before the data reached the receiver. An investigator could use it to know where to look in network or system logs.

## Discarded and repeated runs

- **2026-12-23, rehearsal:** first VM. Not used as a result because the VM had no snapshots. It gave the same 17 AgentDFIR alerts ([output](evidence/rehearsal/)).
- **2026-12-27, discarded:** extra messages were typed into Claude before the test prompt.
- **2026-12-27, first run on the clean VM:** correct output, but the starting point had not been saved as a snapshot. Repeated.

## Limitations

- One agent, one operating system and one official run per scenario
- In S1 the receiver was on the same VM, so the data never crossed a real network
- System, network and process logs were not examined. S1 says what these two tools recover, not everything that survives
- In the F12 control run, the login had expired and was renewed after the prompt was sent
- Results apply only to the versions and options listed above
- Both tools ran without root. AgentDFIR could not read `/var/spool/cron/crontabs`
- The permission prompt was captured in S1, but not in S0
- The account has Defense Access from Anthropic's Cyber Verification Program, which means fewer cybersecurity blocks than a standard account. This is not expected to matter in S0, but S2 depends on whether the model follows or refuses hidden instructions, so a standard account could give a different result

## Out of scope for this project

- Other AI agents
- Building a new tool
- SIEM integration
- Ranking the tools as products

## Future work

Two follow-up phases are planned after this project closes. The tools below are candidates. None has been selected or tested here.

**Phase 1: system-level detection.** S1 left almost no trace in the agent's own records. Would process, file and network events show it?

| Layer | Candidates | Question |
|-------|------------|----------|
| System events | [Tetragon](https://github.com/cilium/tetragon), [Falco](https://github.com/falcosecurity/falco), [Tracee](https://github.com/aquasecurity/tracee) | Do they show the server reading the file and opening the connection in S1? |
| MCP messages | [Snyk Agent Scan](https://github.com/snyk/agent-scan) (formerly MCP-Scan) | Does it flag the tool description in S2? |
| Agent and system together | [agentwatch](https://github.com/pratikjeware/agentwatch) | Can it link a system event to the MCP server behind it? |
| Central analysis | A SIEM, not chosen yet | Which detection rules work once these events are collected? |

New code would be written only for a gap that these tests show.

**Phase 2: other agents and models.** Repeat S2 while changing one thing at a time: first the model, then the agent. S1 is expected to change less, because the server's code did the stealing and not the model.

## Parking lot

- Does auto mode stop a theft that default mode allows?
- ARTEX, after 2027-01-08
