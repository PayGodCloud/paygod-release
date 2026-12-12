# Observed CLI divergence matrix

Run https://github.com/PayGodCloud/paygod-release/actions/runs/48955179047
Workflow commit 694cd5535a8dc1fc5d8e8a7210cea7e1023fea00.
Kit fcb61a2c54f546b6a643ab1d8d9556c13997a268; CLI 0.2.22.

| Fixture | Schema | Compact unsorted matches | Compact sorted matches | Original exit | Mutated exit |
|---|---|---|---|---|---|
| receipt-01 | 0.3 | yes | no | 1 | 1 |
| receipt-02 | 0.3 | yes | no | 1 | 1 |
| receipt-03-live | 0.3 | yes | yes | 0 | 1 |

Original 01 and 02 fail only canonical re-encoding. All three mutations fail hash equality. Original 03 passes. The first two fixtures share the same committed output digest, so they are not independent payload examples. All three are legacy 0.3; version alone does not explain the split. Python compact sorted serialization is a diagnostic proxy, not a normative canonicalizer. Correlation supports an ordering hypothesis, not defect attribution.

Original fixture SHA256:
- 01 f6f2b532a70c1969a0e70a8342ad5a9fefa5810f163b930560b4bfffb9a24931
- 02 cd7fbaf943d691fb25761b14bec6cd26b9a8c001c4f5fc98ee86a5fd4e8178c7
- 03 c28e45d6d5ee4e532a1f2191e72fe2bccb70fe9d3ee746f54958f2e3e363dd6f

Diagnostic workflow success means collection completed, not all receipts passed. Original receipt probe remains red. Next compare exact CLI implementation and applicable legacy draft requirements; ask maintainers whether divergence is intentional. No receipt normalization or authority claim.
