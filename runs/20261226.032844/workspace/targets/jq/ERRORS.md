# BIG ERRORS — action required

- Command: `build`
- Phase: build step
- State: Failed
- Timestamp: 2026-12-26T06:45:10+00:00
- Execution ID: 20261226.063912.696Z-f83e6d87
- Challenge Execution ID: -
- Classification: programmatic acceptance failed: eb8acfdd-7220-54f2-b982-ebd6aa050081
- Evidence / logs: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace/targets/jq/evidence/block-18.md

## Diagnostic

Block "Block 18 · Feature" [block-18] failed its acceptance criteria.
  Story "Verify full conformance with the supplied scoring script and document the interface." [SHIP-002] does not meet its own acceptance criteria:
    - AC eb8acfdd-7220-54f2-b982-ebd6aa050081 — The completed interpreter passes the whole supplied conformance corpus through the supplied scoring script.
        assertion: assert result.returncode == 0, result.returncode → AssertionError: 1
        raised at: eb8acfdd-7220-54f2-b982-ebd6aa050081.py:11
        process exit code: 1
        error: AssertionError: 1
        values at failure:
… (14 more lines truncated)

## Recovery

Run: drydock build jq
  to continue the build. This story resumes where it left off and is retried against the checks it failed.
