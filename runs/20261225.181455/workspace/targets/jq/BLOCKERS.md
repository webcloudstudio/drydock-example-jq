# Blockers: Rate Limit Hit
- target: jq
- source: drydock plan jq --override
- declared: 2026-12-25T13:30:23-05:00

<!-- drydock-state: {"owner": "plan jq", "execution": "20261225.183022.617Z-9385ab84", "attempts": 1} -->

## blocker-001: Provider usage limit
- kind: environmental
- class: provider rate limit
- auto-continue: after 14:50

### Error

provider rate limit 429: You've hit your 5-hour limit · resets 2:50pm (America/New_York)
