# AER-1 native reference baseline

Observed project CI: https://github.com/PayGodCloud/paygod-release/actions/runs/48954576408
PayGod workflow commit: bd612e84ef43558ce07f48b0ad0bd8c25575cf7e
Upstream: https://github.com/zambodotdev/aer1-kit/tree/fcb61a2c54f546b6a643ab1d8d9556c13997a268
Kit v1.6.1, draft-26.

Observed final line:
```
CONFORMANCE OK: 143 vectors, 146 checks, sha256:4ea44dc07125a6f9b7fa472450a30fb56265771cfe87b1772a02b03d1fc166f2
```

The reference runner passed its own corpus in PayGod-operated CI. This is not a PayGod adapter conformance score, independent implementation, issuer trust assessment, or real service acceptance. No payment authority or settlement evaluation.

Observed ID binding cases distinguish expected match, mismatch, resolution and absent ID. Anchor cases distinguish verified, unresolvable, not checked, failed and absent. Preserve these axes separately in future adapters.

Reproduction: see .github/workflows/aer1-native.yml at the workflow commit. Attribution: Brennan Zambo and AER-1 contributors. No corpus vendoring.

Next: review native receipt verifier interface, define a typed adapter with explicit expected context, and test mutations and missing evidence. Do not infer commercial acceptance from a native verified result.
