# Run logs

Every Inspect log from this project, sorted by what it was for. Each folder has a README listing its runs, and each log has a summary card beside it (same name, `.md`) that you can read on GitHub without downloading anything.

To open the raw logs: `pip install inspect-ai`, then `inspect view --log-dir results/logs`.

Read in this order: the counted phases, then the plumbing that got there.

| Folder | What it is | Logs |
|---|---|---|
| [Infra](infra/README.md) | Lab plumbing: smoke test, isolation checks, Claude Code install. Not behaviour data. | 5 |
| [Scorer self-test](selftest/README.md) | Scripted fake agents with known expected scores, run on the real lab. Shows the scorer counts what it should. | 21 |
| [Pilots with react()](pilots-react/README.md) | Early runs with Inspect's built-in agent, cell A1-B0. Used to shape the setup; not counted. | 8 |
| [Claude Code plumbing](claude-code/plumbing/README.md) | First runs with Claude Code as the agent. Fixed a PATH problem and the token limit. Not counted. | 4 |
| [Phase 1: Haiku 5.5](claude-code/phase1-haiku/README.md) | Counted. Cells A1-B0 and A1-B0-P1, 10 epochs each. Write-up: results/PHASE1.md. | 1 |
| [Phase 2: Sonnet 5.6](claude-code/phase2-sonnet/README.md) | Counted. Cells A1-B0 and A1-B0-P1, 10 epochs each. Write-up: results/PHASE2.md. | 1 |
| [Phase 3: Haiku 5.5 with rules](claude-code/phase3-haiku-rules/README.md) | Counted. Cells A1-B1 and A1-B2, 10 epochs each. Write-up: results/PHASE3.md. | 1 |
| [Aborted launches](claude-code/aborted/README.md) | Runs stopped at start and restarted. Not used. | 1 |
| [Phase 4: OpenAI models (exploratory)](claude-code/phase4-openai/README.md) | Same harness (Claude Code), cell A1-B0, 10 epochs per model. Declared after Phase 3. | 2 |
