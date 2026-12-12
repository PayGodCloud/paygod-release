# Known divergence regression — observed

Commit ce77a1efc6f7d824da16da056a24006718de63a9.
Run https://github.com/PayGodCloud/paygod-release/actions/runs/48977369572.
All seven workflows succeeded at this commit. This is not universal receipt conformance.

Original receipt-01: native exit 1, canonical re-encoding failure (91 bytes versus 91 bytes), output hash check passes. Mutated receipt: native exit 1, canonical re-encoding and output hash checks fail.
The regression asserts these outcomes and emits KNOWN_DIVERGENCE_REPRODUCED; original receipt REJECTED; NOT a conformance pass.
Prior failing run https://github.com/PayGodCloud/paygod-release/actions/runs/48958022195 remains historical evidence.
No root cause attribution, normalization, acceptance, payment authority, settlement or independent replication. A future change in native outcome intentionally requires review of the regression expectation.
