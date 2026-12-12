# AER-1 receipt CLI divergence

Observed run: https://github.com/PayGodCloud/paygod-release/actions/runs/48954969983
Workflow commit: 17920498476e02884c90c3608b8146eccbd63e2c
Kit commit: fcb61a2c54f546b6a643ab1d8d9556c13997a268
Fixture: base/test-vectors/valid/receipt-01.json
Fixture SHA256: f6f2b532a70c1969a0e70a8342ad5a9fefa5810f163b930560b4bfffb9a24931
CLI: aer1-verify 0.2.22
Receipt schema: 0.3

Observed CLI:
- PASS sha256(canonical_bytes) equals output_hash
- FAIL canonical form re-encodes byte-exactly (91 bytes vs 91 bytes)
- id state: unverified
- anchor outcome: absent
- exit 1

The reference corpus previously passed 146 checks in run 48954576408.
The original receipt failed the CLI; the mutated receipt was NOT evaluated because the workflow stopped at the original. No defect attribution yet. Possible explanations include legacy canonicalization differences, fixture expectations, or differing verifier scope. Preserve original bytes. Do not repair a receipt and treat it as the same evidence.

Next: capture both exit codes without early termination; compare other valid fixtures; inspect CLI canonicalization and applicable draft rules; report a minimal reproduction upstream only after isolating the discrepancy. No authority, settlement or acceptance claim.
