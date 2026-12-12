# Service acceptance — research ADR candidate

Status: proposed; research only. Source: https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653447324

Keep acceptance downstream of execution and authorization. Preserve native upstream verdicts. Require a claim signed by the authorized acceptor, binding agreement revision and digest, transaction, execution receipt digest and delivered output digest. Missing acceptance is UNKNOWN, explicit rejection is REJECTED, conflicting supplied claims withhold progression. Verify actual artifact bytes and evaluate acceptor scope, expiry and revocation against recipient-pinned trust inputs. Historical validity and current eligibility are distinct.

Reuse existing in-toto/DSSE and authorization mechanisms where suitable; no new standard is asserted. Local SAC V4 prototype is synthetic; reported local rerun: 37 tests passed, 16 manifest entries matched. This commit records the decision, not the prototype code or independent replication. Trust distribution, trusted time, completeness, rollback and equivocation remain open. No Kernel changes, payment authority, settlement execution, MCP or production capability changes. OPA/AMEP native execution remains outstanding. External reply is participant feedback, not AP2 endorsement.

Next: publish reproducible synthetic vectors and verifier after review; compare existing mechanisms before adding extensions. Keep all independent research lanes open.
