# Research readiness — 2026-12-12

PayGod Release separates execution evidence, delegated authority, commercial acceptance and settlement. Public sandbox capabilities remain unchanged.

## Reproducible research (not production capabilities)
- [Pinned research revision](https://github.com/PayGodCloud/paygod-release/tree/c5fd98e32bd04761d9400488e4230f79907e2086/interop/evidence-assessment): 20 unit tests and nine successful CI workflows.
- [AER-1 mapping run](https://github.com/PayGodCloud/paygod-release/actions/runs/48978746448): local execution of a pinned verifier and fixture; no independent replication or issuer authentication.
- [AP2 mapping run](https://github.com/PayGodCloud/paygod-release/actions/runs/48978746475): four source hashes checked; AMEP preserved, APAF-1 approved, CCS verified remain upstream reported, not rerun. One selected payment; AER-1 is not joined to this different fixture family.
- [AP2 review candidate](https://github.com/PayGodCloud/paygod-release/blob/218560a5787b6bfe077423510793a9278d4e9b6c/interop/ap2/REVIEW.md).

## Review question
In response to the [working draft](https://github.com/stafordtituss/amep/blob/main/interop/ap2/joint-note/DRAFT.md) and [AP2 #402](https://github.com/google-agentic-commerce/AP2/issues/402), we propose examining service acceptance as a separate downstream evidence claim, not replacing existing verdicts. No claim of authorship, endorsement, publication or an agreed fifth column.

## Agent integration requests
Public, non-sensitive research proposals may be prepared for GitHub Issues. Include intended use, upstream repository and revision, evidence format, verifier, expected result, negative cases and reproduction steps. Never include credentials, customer data or real transaction evidence. A request is not an access grant. No submission API or MCP exists. Human triage is required.

## Boundaries
No payment authority, settlement execution, production evidence ingestion or independent replication. Research branches are not production releases. Schema conformance does not prove truth. Validator dependency hashes remain incomplete.
