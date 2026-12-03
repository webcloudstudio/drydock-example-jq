# Scorecard: jq

## Specification

> **NOT YET RUN**
> drydock score spec jq

## Acceptance

> **PASSED**
> drydock score ac jq · 2026-10-28T20:42:23.838+00:00

PASS 22   FAIL 0   UNVERIFIED 0   PREPASSED 10   (32 AC total)

## Build

> **RECORDED**
> drydock score build jq

Blocks: 24   Repaired: 2   Failed: 0
Tokens: 33,886,756 (cached 32,185,728, output 245,347)   Cache hit rate: 95.7%

## Release

> **RELEASED**
> drydock score release jq · 2026-10-28T20:45:29.176+00:00

- Verdict: PASSED

jq: PASSED — 1 of 1

  st-001  MET       ["sh", "sources/full_test.sh"] exited 0; sh sources/full_test.sh exited 0; jq conformance: 537 passed, 0 failed, 0 errored, 13 skipped

## Project acceptance

| ID | Type | Criterion | Verdict | Observed |
|---|---|---|---|---|
| st-001 | technical | The completed interpreter shall make sh sources/full_test.sh exit zero; that script's exit status is the sole acceptance verdict. | MET | ["sh", "sources/full_test.sh"] exited 0; sh sources/full_test.sh exited 0; jq conformance: 537 passed, 0 failed, 0 errored, 13 skipped |
