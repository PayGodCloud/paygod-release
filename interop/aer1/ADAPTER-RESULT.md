# Bounded adapter observed result

Run: https://github.com/PayGodCloud/paygod-release/actions/runs/48955737949
Workflow commit: 053594a0ae9518184107c105e95a829c21bd4860
Adapter commit: 62aacf4665a725c073c142580e80d8ab37f7aed9
Fixture SHA256: c28e45d6d5ee4e532a1f2191e72fe2bccb70fe9d3ee746f54958f2e3e363dd6f
Native CLI: aer1-verify 0.2.22

Observed native exit 0, PASS; ID unverified, anchor outcome absent in CLI (not proof that the outer receipt lacks an anchor object). Legacy 0.3 notice explicitly limits metadata binding. Issuer authenticity and agreement binding NOT_EVALUATED; acceptance MISSING_ACCEPTANCE; authority NONE; settlement NOT_EVALUATED; release WITHHELD_NOT_RUN.

Observed positive fixture assertion PASS and appended-space scope rejection PASS. The latter is a fixture identity check, not a general AER-1 integrity verdict. The missing acceptance result is a fixed research output, not a general acceptance evaluator.

Six of seven workflows succeeded at the workflow commit; the original receipt probe remains failed (known canonicalization divergence). No independent replication, real acceptance or payment. Next harden snapshot handling, executable provenance and error cases before expanding scope. Checkout v4 emitted Node 20 deprecation warning.
