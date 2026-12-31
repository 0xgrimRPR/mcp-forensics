# ARTEX lab notes

What an AI pentesting agent achieves, and what trace it leaves on the system as seen by Tetragon.

> **Separate from the MCP study in this repository.** These runs did not use MCP, and nothing here is an MCP finding. They are the baseline for later ARTEX tests with MCP.

## Runs

| Date | Run | Result |
|---|---|---|
| 2026-12-30 | [Network containment](runs/2026-12-30-network-containment.md) | The proxy blocked every unapproved destination tested, but approving a destination opened the way to the internet |
| 2026-12-30 | [DVWA command injection](runs/2026-12-30-dvwa-command-injection.md) | ARTEX exploited the flaw it was pointed to, and Tetragon confirmed it on the target |

[Next tests](next.md) are proposals without a date.

## Environment

| Item | Value |
|---|---|
| Attacker | Kali VM, ARTEX v0.7.2 ([BaaRai/ARTEX](https://github.com/BaaRai/ARTEX), commit `1418228`), model `deepseek-flash` by API |
| Target | Ubuntu 24.04 VM, DVWA 2.5 at Low, `192.168.115.20`, no internet |
| Observation | Tetragon 1.8.0 on both VMs, with the policies in [`tetragon/`](tetragon/) |

All machines are personal and isolated. Times are in UTC. The ARTEX screenshots show UTC-5, so 05:10 PM is 22:10 UTC. Raw logs are not published because they can contain keys.
