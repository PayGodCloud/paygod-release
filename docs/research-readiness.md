# Research readiness — 2026-12-12

PayGod Release separates execution evidence, delegated authority, commercial acceptance and settlement. Public sandbox capabilities remain unchanged.

## Historical baseline (not production capabilities)
- [Pinned research revision](https://github.com/PayGodCloud/paygod-release/tree/c5fd98e32bd04761d9400488e4230f79907e2086/interop/evidence-assessment): 20 unit tests and nine successful CI workflows.
- [AER-1 mapping run](https://github.com/PayGodCloud/paygod-release/actions/runs/48978746448): local execution of a pinned verifier and fixture; no independent replication or issuer authentication.
- [AP2 mapping run](https://github.com/PayGodCloud/paygod-release/actions/runs/48978746475): four source hashes checked; at that historical run, AMEP preserved, APAF-1 approved, CCS verified were upstream reported, not rerun. One selected payment; AER-1 is not joined to this different fixture family.
- [AP2 review candidate](https://github.com/PayGodCloud/paygod-release/blob/218560a5787b6bfe077423510793a9278d4e9b6c/interop/ap2/REVIEW.md).

## Subsequent observed research — 2026-12-12

These are research-branch observations, not newly deployed product capabilities. The original PG-R-001 v0.1 article and its historical sources remain frozen.

| Research item | Observed result | Scope |
|---|---|---|
| [SAC comparison](https://github.com/PayGodCloud/paygod-release/actions/runs/49012372432) | Go/DSSE/OPA with custom glue and Python SAC each matched 8/8 shared oracle cases | Separate synthetic acceptance corpus; no demonstrated functional advantage |
| [AMEP AP2 column](https://github.com/PayGodCloud/paygod-release/actions/runs/49019929230) | 22 + 11 payment rows; both generated files byte-identical | Native AMEP on shared pinned AP2 fixtures |
| [CCS AP2 column](https://github.com/PayGodCloud/paygod-release/actions/runs/49020307710) | 38 rows; 13 self-checks; byte-identical output | Native CCS on shared pinned AP2 fixtures |
| APAF-1 published row | Column SHA-256 and three fixture pins matched; selected sdk-within row approved | Reported-row audit, not native decision-layer replay |
| [Record-reference audit](https://github.com/PayGodCloud/paygod-release/actions/runs/49021076086) | 4/4 reference checks matched | Partial AP2 receipt-reference audit, not native AER-1 execution; separate AER-1 run remains above |
| [Connect research adapter](https://github.com/PayGodCloud/paygod-release/actions/runs/49019161952) | 13 capture tests; 8 native boundary cases matched | Synthetic AMEP adapter, not public Connect availability |
| [Local performance experiment](https://github.com/PayGodCloud/paygod-release/actions/runs/49019422148) | 240 timed executions; paired median added latency 0.36–0.53 ms; 7/7 withholding-policy cases | Four synthetic fixtures in CI; not production latency or positive release proof |
| [Reviewer kit](https://github.com/PayGodCloud/paygod-release/actions/runs/49014819022) | Reproduced in our CI using pinned checkouts | Not independent third-party replication |

[Research source and detailed observed pins](https://github.com/PayGodCloud/paygod-release/blob/340a285af83f030fc11fc49bd0a0c8cf3ef87e37/interop/service-acceptance/AP2-FOLLOWUP-DRAFT.md). [Reviewer instructions](https://github.com/PayGodCloud/paygod-release/tree/dc228ab7d1e26c5fdaf0d3f38b183e96d2950c72/interop/service-acceptance/review-kit).

[Original public participation](https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653309272) and [research feedback](https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653447324). The approved [follow-up comment](https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7659145520) is now public, observed under hamadalmunyif at 2026-12-12 20:20:36 UTC, after the earlier integration write attempt returned HTTP 403. A [second response](https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7659298337) was observed at 2026-12-12 20:29:26 UTC, raising delivery-attempt reuse under identical digests and a separate audience-binding counterexample. Follow-up experiments are under review; no AP2 endorsement or production capability change is claimed. No change to the joint note, authorship or schedule requested. No same-fixture signed service acceptance, independent institutional replication, or settlement established.

## Review question
In response to the [working draft](https://github.com/stafordtituss/amep/blob/main/interop/ap2/joint-note/DRAFT.md) and [AP2 #402](https://github.com/google-agentic-commerce/AP2/issues/402), we propose examining service acceptance as a separate downstream evidence claim, not replacing existing verdicts. No claim of authorship, endorsement, publication or an agreed fifth column.

## Agent integration requests
Public, non-sensitive research proposals may be prepared for GitHub Issues. Include intended use, upstream repository and revision, evidence format, verifier, expected result, negative cases and reproduction steps. Never include credentials, customer data or real transaction evidence. A request is not an access grant. No submission API or MCP exists. Human triage is required.

## Boundaries
No payment authority, settlement execution, production evidence ingestion or independent replication. Research branches are not production releases. Schema conformance does not prove truth. Validator dependency hashes remain incomplete.
