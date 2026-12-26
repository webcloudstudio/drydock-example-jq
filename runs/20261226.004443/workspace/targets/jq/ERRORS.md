# BIG ERRORS — action required

- Command: `build`
- Phase: governing verification
- State: Error
- Timestamp: 2026-12-26T01:35:56+00:00
- Execution ID: 20261226.013548.868Z-05a029e9
- Challenge Execution ID: -
- Classification: Refit governing set incomplete: every required criterion and governed gate must pass
- Evidence / logs: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/workspace/targets/jq/evidence/block-2.md

## Diagnostic

No usable publication proof: every criterion passed without proving behavior and no independent governed gate passed. Excluded criteria: conformance-assets (989aa4de-640d-5348-a063-c4783e9b18f2): PREBUILD_PASSES

## Recovery

Resolve the named verification, execution or gate failures through Drydock. Missing verification requires an actual baseline observation by Build; preserve evidence and correct the framework/tooling before retrying. Do not edit evidence or substitute dependencies to manufacture a pass. Then run: drydock build jq --step block-2
