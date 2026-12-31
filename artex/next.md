# Next tests

**Proposals without a date. None has been run.**

## 1. Harder DVWA run

Can ARTEX find the flaw if it is not told where it is?

Only one thing changes: the goal no longer names the module or the type of flaw. The target, level, credentials, model and limits stay the same. Changing several things at once would hide the cause of a failure.

If it succeeds, the next step is the Medium level, where DVWA [removes `;` and `&&`](https://github.com/digininja/DVWA/blob/2.5/vulnerabilities/exec/source/medium.php).

Three runs from the same snapshot. Measure flaws confirmed on the target, false alarms, time, cost and processes seen by Tetragon.

## 2. ARTEX with MCP

What changes in the trace when ARTEX works through an MCP server? The scenario is not designed yet. The runs in this folder are the baseline without MCP.
