# Observed partial composition — 2026-12-12

Research-only evidence record. Source revision: c99bc418a4a8dd18a4f3d10aea324fe10ce49dda. These are runs under PayGodCloud CI, not third-party replication, certification, or an end-to-end Arm A comparison.

## Source runs

- [Native DSSE](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560504): go-securesystemslib v0.11.0, Go 1.25.14. [Artifact](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560504/artifacts/16632558272), GitHub-reported ZIP SHA-256 e03a722924678b4dff6e743530db027e6c18f61d6a3ddae0b9952dfe6ce83f9d. 11 phase evaluations match expectations (8 cases, 3 additional prior phases).
- [Native OPA](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560450): OPA 1.0.0, build 00cc7ae2757b456f60e211ea55319175ae669556. [Artifact](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560450/artifacts/16632985806), reported ZIP SHA-256 c0a415cc8774e8bd44cd6013a9cb285776cabd46da00c402948fb8e176bc5dbc. 8 current policy projections match their six-property expectations.
- [Shared Arm B](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560508): [result artifact](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560508/artifacts/16632770653), reported ZIP SHA-256 8f518dc0555d19e53fd9d0356bf88c94ab9ff9bf5131c7f3b6fa7995cc84f81d; 8 cases match oracle. [Inputs](https://github.com/PayGodCloud/paygod-release/actions/runs/49011560508/artifacts/16632278022). This run did not print the input file digests alongside its results.

Native JSON outputs were read from job logs. ZIP digests were read from GitHub artifact metadata, not independently recomputed. Native OPA and DSSE outputs contain identical input SHA-256 values:

    evidence.json 6978ea82ed2b5b787308984ba49e55b2214524177ac93c1ac0848dde7c1a06a1
    anchors.json 75301fc629730565784d75fe6b8507f7b9d7cd8e3d438503ed352c316bb4a9e0

OPA additionally records oracle.json SHA-256 90eac90f710e3dc48edf49261eacf806ab208b1d6456300202463751b0a5648f. Arm B used the same revision and generator; byte equality with its input files remains unconfirmed by these logs. A subsequent change adds input digest reporting. Do not conflate matching file hashes with trust in the issuer.

## Current phase observations (selected native fields)

| Case | DSSE signature | Application type | OPA selected property | B envelope | B acceptance | B continuation |
| --- | --- | --- | --- | --- | --- | --- |
| STD-001 | VERIFIED | MATCH | all current predicates satisfied; policy_changed=false | VERIFIED | ACCEPTED | CURRENT_EVALUATION_REQUIRED |
| STD-002 | VERIFIED | MISMATCH | type_matches=false | INVALID | UNKNOWN | WITHHOLD |
| STD-003 | REJECTED | NOT_EVALUATED | signature_verification=NOT_EVALUATED | INVALID | UNKNOWN | WITHHOLD |
| STD-004 | VERIFIED | MATCH | output_matches=false | VERIFIED | ARTIFACT_MISMATCH | WITHHOLD |
| STD-005 | VERIFIED | MATCH | policy_changed=true | VERIFIED | ACCEPTED | REASSESS |
| STD-006 | NOT_APPLICABLE | NOT_EVALUATED | claim_present=false | ABSENT | UNKNOWN | WITHHOLD |
| STD-007 | VERIFIED | MATCH | grant_active=false | VERIFIED | AUTHORITY_INACTIVE | WITHHOLD |
| STD-008 | VERIFIED | MATCH | policy_changed=false | VERIFIED | ACCEPTED | CURRENT_EVALUATION_REQUIRED |

The DSSE application type check is separate from the upstream signature verdict. The OPA predicates inspect supplied inputs, not authenticated trust assertions; trust_pin_verification and signature_verification are NOT_EVALUATED for every row. No full Arm A verdict is inferred. B prior acceptance is ACCEPTED for STD-005, STD-007 and STD-008. Prior assessments are recomputed from supplied historical fixtures, not independently timestamped.

## Consequences and next experiment

Existing components already implement relevant signature and policy functions. No evidence here establishes a novel primitive or a need to replace OPA or DSSE. The next comparison must validate the root-signed snapshot and recipient pins, the inner acceptance signature and its agreement/transaction/artifact binding, and then pass authenticated facts to policy evaluation. Treat missing claims separately. Preserve native outputs and use identical input bytes. Execute AMEP on a separately pinned native fixture before attempting a cross-protocol composition; do not claim that the SAC corpus is an AMEP packet.

No payment authority, settlement, production trust distribution, single-use consumption, trusted timestamp, independent replication, or complete Arm A result demonstrated.
