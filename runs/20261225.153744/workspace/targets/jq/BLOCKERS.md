# Blockers: Uat Stage
- target: jq
- source: drydock uat jq
- declared: 2026-12-25T13:02:01-05:00

<!-- drydock-state: {"owner": "uat jq", "execution": "", "attempts": 1} -->

## blocker-001: initial-build-1
- kind: environmental
- class: uat stage
- auto-continue: no

### Error

drydock build jq exited 1.

stderr:
error: build failed for jq: 3 step(s)
  Run Failed - Next Steps
  Target   jq
  Failed   BLT-012 — closed/failed: programmatic acceptance failed: 40e1a88b-cef1-53f0-89e1-7931d80a6e43
  Next     DRYDOCK_WORKSPACE=/home/barlo/projects/drydock/uat/jq/runs/20261225.153744/workspace drydock diagnose jq --no-apply

Evidence:
  stderr: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/evidence/commands/12-initial-build-1.stderr.log
  stdout: /home/barlo/projects/drydock/uat/jq/runs/20261225.153744/evidence/commands/12-initial-build-1.stdout.log

### Why blocked

The build did not complete. UAT stopped before acceptance tests and scoring because the application is unfinished. Resolve the build error above before rerunning UAT.
