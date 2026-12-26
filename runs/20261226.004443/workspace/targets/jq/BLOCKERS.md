# Blockers: Uat Stage
- target: jq
- source: drydock uat jq
- declared: 2026-12-25T20:35:56-05:00

<!-- drydock-state: {"owner": "uat jq", "execution": "", "attempts": 1} -->

## blocker-001: initial-build-1
- kind: environmental
- class: uat stage
- auto-continue: no

### Error

drydock build jq exited 1.

stderr:
error: build failed for jq: 1 step(s)
  Run Failed - Next Steps
  Target   jq
  Failed   conformance-staging — closed/failed: Refit governing set incomplete: every required criterion and governed gate must pass
  Next     DRYDOCK_WORKSPACE=/home/barlo/projects/drydock/uat/jq/runs/20261226.004443/workspace drydock diagnose jq --no-apply

Evidence:
  stderr: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/evidence/commands/12-initial-build-1.stderr.log
  stdout: /home/barlo/projects/drydock/uat/jq/runs/20261226.004443/evidence/commands/12-initial-build-1.stdout.log

### Why blocked

The build did not complete. UAT stopped before acceptance tests and scoring because the application is unfinished. Resolve the build error above before rerunning UAT.
