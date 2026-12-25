# BIG ERRORS — action required

- Command: `build`
- Phase: build step
- State: Failed
- Timestamp: 2026-12-25T18:01:52+00:00
- Execution ID: 20261225.180039.255Z-1a271025
- Challenge Execution ID: -
- Classification: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43
- Evidence / logs: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/workspace/targets/jq/evidence/block-15.md

## Diagnostic

Block "Block 15 · Service" [block-15] failed its acceptance criteria.
  Story "Provide input, diagnostics, halting, environment and build predicate builtins." [BLT-012] does not meet its own acceptance criteria:
    - AC 40e1a88b-cef1-53f0-89e1-7931d80a6e43 — The environment is visible through env and $ENV, the diagnostic builtins pass values through, and the build facts and modulemeta behave as planned.
        assertion: assert result.returncode == 0, result.returncode → AssertionError: 3
        raised at: 40e1a88b-cef1-53f0-89e1-7931d80a6e43.py:24
        process exit code: 1
        error: AssertionError: 3
        values at failure:
… (17 more lines truncated)

## Recovery

Run: drydock build jq
  to continue the build. This story resumes where it left off and is retried against the checks it failed.
