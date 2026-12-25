# BIG ERRORS — action required

- Command: `build`
- Phase: LLM execution
- State: Error
- Timestamp: 2026-12-25T03:02:16+00:00
- Execution ID: 20261225.030214.889Z-2cd074be
- Challenge Execution ID: -
- Classification: provider error
- Evidence / logs: /home/barlo/projects/drydock/uat/jq/runs/20261225.015526/workspace/targets/jq/evidence/block-10.md

## Diagnostic

provider error: Failed to authenticate: OAuth session expired and could not be refreshed

## Recovery

Inspect the execution evidence, correct the execution issue, then run: drydock build jq --step block-10
