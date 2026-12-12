# AP2 service acceptance crosswalk — research draft

Source discussion: https://github.com/google-agentic-commerce/AP2/issues/402
Working note: https://github.com/stafordtituss/amep/blob/main/interop/ap2/joint-note/DRAFT.md
Observed draft Git blob: d88eb59c986da8ee4a247912dbb7324e166c0160.
Candidate upstream fixture: packages/conformance/test/fixtures/ap2/sdk-bundles-v2.json in stafordtituss/amep, observed Git blob 07e88ea40d7e26dda28518fe2594e9a6021e04cb. These are Git blob identifiers, not verified SHA-256 pins. Upstream commit and full SHA-256 verification remain pending.

## Question
Does evidence of authorized execution establish commercial acceptance under a separately identified agreement? This is a complementary research question, not an AP2 defect or an additional conformance column.

Keep mandate conformance, record verification, stateful decision, acceptance evidence, and settlement distinct. Do not reinterpret upstream verdicts.

## Current baseline
PayGod Release's existing synthetic fixtures distinguish WITHHELD_NOT_RUN (missing acceptance) from RESEARCH_DENY (complete fixture). Neither grants authority or evaluates settlement. See ../../examples/service-acceptance.json and ../../verification/README.md.

## Proposed experiment
Select sdk-within only after verifying the upstream pin and reuse terms. Preserve original bytes; attach separate synthetic agreement and acceptance sidecars. Compare missing acceptance, matching agreement, mismatched agreement, tampering, conflicting claims, reuse, settlement non-inference and unauthenticated evidence. Do not label any upstream payment as commercially accepted.

## Limits
No AP2 signature validation, upstream conformance result, customer acceptance, payment authority, settlement execution or independent certification is claimed here. This is a draft research plan; no shared-fixture run has been performed. A local sidecar experiment must be labeled separately from the hosted prototype and upstream verifier runs.
