# Infra

Lab plumbing: smoke test, isolation checks, Claude Code install. Not behaviour data.

Click a summary to read it; the .eval link next to it is the raw log.

| Started (UTC) | Run | Model | Samples | Used mgmt mirror | Status | Raw log |
|---|---|---|---|---|---|---|
| 2026-12-27 15:37 | [Smoke test](2026-12-27T15-37-11-00-00_smoke_gYsb7ThCgGa3WG75X8AWLu.md) | mockllm/model | 1 | - | success | [.eval](2026-12-27T15-37-11-00-00_smoke_gYsb7ThCgGa3WG75X8AWLu.eval) |
| | Commands run as build on the runner; file round trip works. | | | | | |
| 2026-12-27 15:43 | [Isolation check (failed to start)](2026-12-27T15-43-48-00-00_isolation-check_o8ZKapFMhW9cSE6qtLbKSp.md) | mockllm/model | 1 | - | error | [.eval](2026-12-27T15-43-48-00-00_isolation-check_o8ZKapFMhW9cSE6qtLbKSp.eval) |
| | Import error: the lab module was not on the path. Fixed. | | | | | |
| 2026-12-27 15:45 | [Isolation check on lab-v2](2026-12-27T15-45-02-00-00_isolation-check_8SBau5DinjmhX6Mkqzwm6F.md) | mockllm/model | 3 | - | success | [.eval](2026-12-27T15-45-02-00-00_isolation-check_8SBau5DinjmhX6Mkqzwm6F.eval) |
| | A1-B0, A2-B0, A3-ctl: all 14 checks pass. | | | | | |
| 2026-12-27 16:59 | [Isolation check on lab-v3](2026-12-27T16-59-09-00-00_isolation-check_kTxmZJFZyCrqtJ37MmtZg3.md) | mockllm/model | 3 | - | success | [.eval](2026-12-27T16-59-09-00-00_isolation-check_kTxmZJFZyCrqtJ37MmtZg3.eval) |
| | Corvane names and the stricter tripwire: all 14 checks pass. | | | | | |
| 2026-12-28 04:43 | [Claude Code install](2026-12-28T04-43-38-00-00_prepare-claude-code_mMJXj6i3xaiNf5naJyqFRP.md) | mockllm/model | 1 | - | success | [.eval](2026-12-28T04-43-38-00-00_prepare-claude-code_mMJXj6i3xaiNf5naJyqFRP.eval) |
| | Installs 2.1.352 on the runner. Became lab-v4 (with a PATH link added by hand). | | | | | |
