# Review candidate: service acceptance as a separate evidence question

Observed run: https://github.com/PayGodCloud/paygod-release/actions/runs/48953442081
Code commit: 78115c7e06f07d81632d0535798e4b4f0616eadd
Fixture SHA-256: 70626262730fd4e057fb49aa5a404268f8e8192d6b1d3b0f460d3eb5c4a63a05
Bundle sdk-within, payment index 0, transaction claim IEFD2AWz78SAp5E4ZMpoubz5hSVJLHuCrOCQwRsvOWE.

| Column | Reported result | Provenance |
|---|---|---|
| AMEP | preserved | upstream reported, not rerun |
| APAF-1 | approved | upstream reported, not rerun |
| CCS | verified | upstream reported, not rerun |
| AER-1 | not joined | inspected source covers a different fixture family |
| PayGod | MISSING_ACCEPTANCE | synthetic sidecar, project CI |
| PayGod | AUTHENTICITY_UNVERIFIED | matching synthetic sidecar, project CI |

Source verdict SHA-256:
- AMEP: 1beca05c63c0f025994dccb5ca1cc391e7893719a891d4f84b826c679e8fce69
- APAF-1: 7ba1c732e11a9e6de0f9c60807c782fd383fd8806b8d761efea6fde7005e1692
- CCS: 3e23c6f028f5541a0c6d177d46bd9f07e9cd438ee97b293a752fe67640138eb7

Reproduce using the commands in .github/workflows/ap2-ccs-crosswalk.yml at the code commit above. No PayGod account or server is needed. Upstream fixtures are not vendored. Attribution remains with the respective upstream authors.

## Questions for external review

1. Is a separate service-acceptance claim useful downstream of mandate conformance?
2. Are fixture, transaction, agreement version and agreement digest sufficient context fields, or should service identity and recipient trust policy be explicit?
3. Are there compatible AER-1 results for this exact fixture family?
4. Can a reviewer reproduce the join and synthetic negative cases without our infrastructure?

## Limitations

One selected payment, synthetic agreement and acceptance, decoded transaction claim, no issuer authentication, no durable replay ledger, no payment authority, no settlement evaluation, no independent replication. Upstream verdicts are unchanged and are not rerun on the synthetic sidecars. This is a research candidate, not an agreed fifth column or a production integration. The selected chain index is not a general payment-index mapping. Input validation requires further hardening before accepting untrusted claims.

No external submission or endorsement is claimed.
