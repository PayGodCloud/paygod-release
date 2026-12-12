# Evidence Assessment Contract v0.1 — research proposal

Status: proposed, not a production API or Kernel change.

## Purpose
Preserve native verifier outcomes without treating execution, mandate conformance, integrity, authenticity, commercial acceptance or settlement as interchangeable.

## Required record dimensions
| Field | Meaning |
|---|---|
| evidence_sha256 | SHA-256 of exact input bytes |
| verifier | Name, version and distribution digest where observed |
| native_verdict | Original vocabulary, exit code where applicable, and output reference |
| provenance | LOCAL_EXECUTION or UPSTREAM_REPORTED_NOT_RERUN |
| integrity | Separate assessment with evidence reference or NOT_EVALUATED |
| issuer_authenticity | Separate assessment or NOT_EVALUATED |
| context_binding | Agreement, version, transaction and service binding, or NOT_EVALUATED |
| acceptance | Separate commercial acceptance assessment or NOT_EVALUATED |
| replay | Separate replay assessment or NOT_EVALUATED |
| authority | NONE for this research scope |
| settlement | NOT_EVALUATED |
| release | WITHHELD_NOT_RUN |

## Invariants
- Native PASS does not imply acceptance, authenticity, authorization or settlement.
- Reported upstream verdicts are not locally reproduced verdicts.
- Missing context must not be invented or inferred from a native verdict.
- A distribution digest identifies bytes, not publisher trust.
- Conflicting assessments remain separate; no majority voting or silent normalization.
- An execution error is not an evidence rejection.
- Research records cannot grant payment authority.
- No claim of independent replication without an independent operator.

## Initial mapping targets
AER-1: pinned receipt-03-live, native PASS, issuer and agreement not evaluated, missing acceptance, no authority. Known receipt-01 divergence remains a rejection, not a conformance pass.
AP2: selected pinned sdk-within transaction, AMEP preserved, APAF approved, CCS verified as upstream-reported observations, not rerun. AER-1 first-family observation must not be joined to the v2 fixture.
Each observation is a separate record. Synthetic acceptance tests must remain labeled synthetic.

## Next implementation
Define strict schema, validate examples and negative cases, then map actual observed artifacts. No Kernel integration or public capability change until reviewed.
