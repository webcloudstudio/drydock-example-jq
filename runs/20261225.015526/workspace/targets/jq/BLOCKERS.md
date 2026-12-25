# Blockers: Login Required
- target: jq
- source: drydock build jq --override --repair-attempts 6
- declared: 2026-12-24T22:02:16-05:00

<!-- drydock-state: {"owner": "build jq", "execution": "20261225.030214.889Z-2cd074be", "attempts": 1} -->

## blocker-001: Provider login expired
- kind: environmental
- class: provider authentication required
- auto-continue: no

### Error

provider error: Failed to authenticate: OAuth session expired and could not be refreshed
