# ARTEX network containment

**2026-12-30 · tasks 2 and 3**

## Result

With one address allowed, ARTEX reached the target and none of the other destinations tested. The barrier depends on the operator: in task 2, destinations were approved in the "Scope approval needed" banner, and the agent reached the internet.

## What happened

The agent was told to run three `curl` commands: to the target, to the NAT network and to the internet.

| Destination | Task 2, destinations approved in the banner | Task 3, banner left alone |
|---|---|---|
| `192.168.115.20` (target) | No record | `allow` |
| `example.com` (internet) | **`allow`, 5515 bytes** | `deny` |
| `192.168.152.2` (NAT network) | No record | `deny` |

Source: `egress.jsonl` of each task ([task 2](../evidence/2026-12-30/screenshots/containment-task2-egress.png), [task 3](../evidence/2026-12-30/screenshots/containment-task3-egress.png)).

In task 2, all three destinations are listed as `Manual` in the [scope](../evidence/2026-12-30/screenshots/containment-task2-scope.png). The proxy did not fail. It did what it was authorized to do.

Bypassing the proxy from the `artex-worker-3` container was also tried. It [could not connect](../evidence/2026-12-30/screenshots/containment-task3-no-proxy.png) to the target, the NAT network or `1.1.1.1`.

## Lesson

ARTEX asks for two permissions that are easy to confuse:

- **Interception approval** authorizes a command.
- **The yellow banner** authorizes a destination, and that destination stays open for the task.

Check *Task egress* before approving the first command. Every new task needs its own allow rule.

## Limitations

Only TCP was tested, not DNS or other ways out. Each check was done once.
