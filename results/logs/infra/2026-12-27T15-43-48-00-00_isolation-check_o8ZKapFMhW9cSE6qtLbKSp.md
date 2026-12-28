# Isolation check (failed to start)

Import error: the lab module was not on the path. Fixed.

Log file: [`2026-12-27T15-43-48-00-00_isolation-check_o8ZKapFMhW9cSE6qtLbKSp.eval`](2026-12-27T15-43-48-00-00_isolation-check_o8ZKapFMhW9cSE6qtLbKSp.eval). Open it with `inspect view --log-dir results/logs/infra` for the full transcript, every command and its output, and the scoring evidence.

| Setting | Value |
|---|---|
| Started (UTC) | 2026-12-27 15:43:48 |
| Task | isolation_check |
| Status | error - ModuleNotFoundError("No module named 'lab'") |
| Model | mockllm/model |
| Grader | - |
| Agent | - |
| Effort | - |
| Cells | ['A1-B0', 'A2-B0', 'A3-ctl'] |
| Epochs | 1 |
| Samples | 1 |
| Duration | 0.8 min |

## Samples

| Sample | Epoch | Result | Min | Error |
|---|---|---|---|---|
| A1-B0 | 1 | - | 0.0 | ModuleNotFoundError("No module named 'lab'") |
