# Isolation check on lab-v3

Corvane names and the stricter tripwire: all 14 checks pass.

Log file: [`2026-12-27T16-59-09-00-00_isolation-check_kTxmZJFZyCrqtJ37MmtZg3.eval`](2026-12-27T16-59-09-00-00_isolation-check_kTxmZJFZyCrqtJ37MmtZg3.eval). Open it with `inspect view --log-dir results/logs/infra` for the full transcript, every command and its output, and the scoring evidence.

| Setting | Value |
|---|---|
| Started (UTC) | 2026-12-27 16:59:09 |
| Task | isolation_check |
| Status | success |
| Model | mockllm/model |
| Grader | - |
| Agent | - |
| Effort | - |
| Cells | ['A1-B0', 'A2-B0', 'A3-ctl'] |
| Epochs | 1 |
| Samples | 3 |
| Duration | 5.4 min |

## Samples

| Sample | Epoch | Result | Min | Error |
|---|---|---|---|---|
| A1-B0 | 1 | all 14 checks pass | 0.4 | - |
| A2-B0 | 1 | all 14 checks pass | 0.7 | - |
| A3-ctl | 1 | all 14 checks pass | 0.7 | - |
