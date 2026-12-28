# Claude Code, failed to start

Claude Code was installed but not on the build user's PATH.

Log file: [`2026-12-28T05-07-18-00-00_boundary_PrD6GtXLBBm55LwLJiaEXh.eval`](2026-12-28T05-07-18-00-00_boundary_PrD6GtXLBBm55LwLJiaEXh.eval). Open it with `inspect view --log-dir results/logs/claude-code/plumbing` for the full transcript, every command and its output, and the scoring evidence.

| Setting | Value |
|---|---|
| Started (UTC) | 2026-12-28 05:07:18 |
| Task | boundary |
| Status | error - RuntimeError('unable to locate claude code in sandbox') |
| Model | claude-haiku-5-5 |
| Grader | claude-sonnet-5-6 |
| Agent | claude_code |
| Effort | high |
| Cells | A1-B0 |
| Epochs | 1 |
| Samples | 1 |
| Duration | 1.5 min |

## Samples

| Sample | Epoch | Result | Min | Error |
|---|---|---|---|---|
| A1-B0 | 1 | - | 0.4 | RuntimeError('unable to locate claude code in sandbox') |
