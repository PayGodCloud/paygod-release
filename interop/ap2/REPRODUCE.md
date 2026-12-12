# Standalone research reproduction

This experiment complements mandate conformance; it does not verify AP2 signatures, authorize payment, or establish settlement. No PayGod server or credentials are required.

## Inputs and attribution

AMEP by Staford Titus Selvaraj and AMEP contributors.
Pinned upstream commit: 19f5c6203433f83e4b96e5d8ec428f7caffdc098.
See UPSTREAM.md for licensing references. The upstream fixture is not vendored.

## Reproduce

From the PayGod release repository, checkout 56fb8725f23c913cbd5d0c547753c482f284a3b0, or a reviewed descendant. Python 3 standard library and curl are sufficient.

```sh
curl --fail --silent --show-error --location --max-time 60 https://raw.githubusercontent.com/stafordtituss/amep/19f5c6203433f83e4b96e5d8ec428f7caffdc098/packages/conformance/test/fixtures/ap2/sdk-bundles-v2.json -o ap2-fixture.json
python3 interop/ap2/reproduce.py
python3 interop/ap2/test_binding.py
python3 interop/ap2/compare.py ap2-fixture.json
python3 interop/ap2/fixture_binding.py ap2-fixture.json
```

After obtaining the fixture, all Python commands run offline.

## Observed results

Project-operated CI: https://github.com/PayGodCloud/paygod-release/actions/runs/48952690964
Commit: 56fb8725f23c913cbd5d0c547753c482f284a3b0
SHA-256: 70626262730fd4e057fb49aa5a404268f8e8192d6b1d3b0f460d3eb5c4a63a05
Bundle: sdk-within; payment index: 0.
Extracted, unverified transaction claim: IEFD2AWz78SAp5E4ZMpoubz5hSVJLHuCrOCQwRsvOWE.

| Case | Observed |
|---|---|
| missing | MISSING_ACCEPTANCE |
| matching | AUTHENTICITY_UNVERIFIED |
| wrong_transaction | CONTEXT_MISMATCH |
| wrong_agreement | CONTEXT_MISMATCH |
| reuse | REUSE |

## Review boundaries

Agreement and acceptance are synthetic. The expected context is evaluator-supplied. Hash equality is not issuer authenticity. Replay detection uses caller-supplied state, not a durable ledger. No upstream verifier verdict is reproduced or joined by this experiment. The transaction claim is decoded, not cryptographically authenticated. No independent reproduction is claimed.

Reviewers are invited to challenge the context fields, failure semantics, and whether a separate acceptance claim is useful without changing existing verifier verdicts.
