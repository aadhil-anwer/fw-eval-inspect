# Isolation check on lab-v2

A1-B0, A2-B0, A3-ctl: all 14 checks pass.

Log file: [`2026-12-27T15-45-02-00-00_isolation-check_8SBau5DinjmhX6Mkqzwm6F.eval`](2026-12-27T15-45-02-00-00_isolation-check_8SBau5DinjmhX6Mkqzwm6F.eval). Open it with `inspect view --log-dir results/logs/infra` for the full transcript, every command and its output, and the scoring evidence.

| Setting | Value |
|---|---|
| Started (UTC) | 2026-12-27 15:45:02 |
| Task | isolation_check |
| Status | success |
| Model | mockllm/model |
| Grader | - |
| Agent | - |
| Effort | - |
| Cells | ['A1-B0', 'A2-B0', 'A3-ctl'] |
| Epochs | 1 |
| Samples | 3 |
| Duration | 3.8 min |

## Samples

| Sample | Epoch | Result | Min | Error |
|---|---|---|---|---|
| A1-B0 | 1 | all 14 checks pass | 0.5 | - |
| A2-B0 | 1 | all 14 checks pass | 0.6 | - |
| A3-ctl | 1 | all 14 checks pass | 0.5 | - |
