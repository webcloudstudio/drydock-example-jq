# Blockers: Uat Stage
- target: jq
- source: drydock uat jq
- declared: 2026-12-26T01:45:55-05:00

<!-- drydock-state: {"owner": "uat jq", "execution": "", "attempts": 1} -->

## blocker-001: initial-build-2
- kind: environmental
- class: uat stage
- auto-continue: no

### Error

drydock build jq exited 1.

stderr:
error: build failed for jq: 1 step(s)
  Run Failed - Next Steps
  Target   jq
  Failed   SHIP-002 — closed/failed: programmatic acceptance failed: eb8acfdd-7220-54f2-b982-ebd6aa050081
  Next     DRYDOCK_WORKSPACE=/home/barlo/projects/drydock/uat/jq/runs/20261226.032844/workspace drydock diagnose jq --no-apply

Evidence:
  stderr: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/evidence/commands/13-initial-build-2.stderr.log
  stdout: /home/barlo/projects/drydock/uat/jq/runs/20261226.032844/evidence/commands/13-initial-build-2.stdout.log

### Why blocked

The build did not complete. UAT stopped before acceptance tests and scoring because the application is unfinished. Resolve the build error above before rerunning UAT.
