# AP2 #402 follow-up candidate — 2026-12-12

Status: internal review candidate on research branch; not posted to AP2. No agreed additional column, authorship, endorsement, or request to delay the joint note.

## Review basis

- Our original comment: https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653309272
- Brennan Zambo's response: https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653447324
- Readiness record, retaining the distinction between locally observed and upstream-reported AP2 results: https://github.com/PayGodCloud/paygod-release/blob/ae18fa255071c94ecea4528ef7847e261486245f/docs/research-readiness.md

## Response to the specific technical feedback

| Feedback | Evidence |
|---|---|
| Separate downstream acceptance | SAC is a separate signed claim; no upstream verifier modified. |
| Revision A must not validate B | test_portable_fixture.PortableFixture.test_wrong_revision changes recipient revision while retaining the signed evidence; expects CONTEXT_MISMATCH. |
| Absent acceptance is unknown | STD-006 in both arms: UNKNOWN / WITHHOLD. B envelope ABSENT. |
| Acceptor signs, not executor | test_typed_claim.TypedClaim.test_wrong_inner_key rejects executor-signed inner claim; test_same_actor withholds under distinct-actor policy. |
| Bind delivered output | test_substituted_artifact; STD-004 in both arms. |
| Preserve upstream meanings | Native AMEP preserved/unresolved/violated recorded independently from SAC; negative boundary cases withhold. |

61 unit tests and A/B 8/8 on identical reported input digests: https://github.com/PayGodCloud/paygod-release/blob/ae18fa255071c94ecea4528ef7847e261486245f/interop/service-acceptance/COMPARISON-RESULTS.md

Native AMEP source 9547a58a984d64720cf098dbfbfb5cc6e39fe3bd, Python 3.11.18: 785/785 single-packet vectors and 7/7 cross-packet sequences (20 steps), plus 3 negative boundary, 5 synthetic join and 4 recipient-scope cases. Observed in https://github.com/PayGodCloud/paygod-release/actions/runs/49013689250 and prior runs https://github.com/PayGodCloud/paygod-release/actions/runs/49013477668 and https://github.com/PayGodCloud/paygod-release/actions/runs/49013186418. Artifact https://github.com/PayGodCloud/paygod-release/actions/runs/49013689250/artifacts/16632669795. These are native upstream fixtures, NOT a rerun of the AP2 joint fixture family or independent third-party replication. The committed sequence file SHA-256 was 8e6f4616d763bb80e9ab448c78bda950432d6669f24a642f27a7e96493e90bb4.

## New observed native AP2 reproduction

At PayGodCloud revision 477d13190971ea7ed34f1d8cc3122a29970b3178, AMEP's original Node command `node interop/ap2/verdicts.mjs --check` succeeded at upstream revision 9547a58a984d64720cf098dbfbfb5cc6e39fe3bd. Both native column files were byte-identical to regeneration (22 + 11 payment rows). The three fixture and two verdict SHA-256 values match the prefixes in the joint working draft (blob d88eb59c986da8ee4a247912dbb7324e166c0160).

- https://github.com/PayGodCloud/paygod-release/actions/runs/49019929230
- https://github.com/PayGodCloud/paygod-release/actions/runs/49019929230/artifacts/16635233984
- verdicts.json: 93aa9005beb32af0f1ba51666b45627b24b9c004da438c488af9d818fbf99b10
- verdicts-checkout.json: 1beca05c63c0f025994dccb5ca1cc391e7893719a891d4f84b826c679e8fce69
- selected sdk-within / payment 1 / IEFD2AWz78SAp5E4ZMpoubz5hSVJLHuCrOCQwRsvOWE: preserved / -.

This is a PayGodCloud-run reproduction of the native AMEP AP2 column, not a new independent verifier implementation, not a rerun of every column, and not a joined acceptance experiment. APAF-1's published selected row was inspected at 7b7388eff1c1a0856c264fbdab9d002f236b2f08 and reports approved on the same transaction and fixture pin. CCS replay and APAF-1 reported-row audit workflow added at 271a48be1a15727a470528afd2e4efb63e5c8a11; results pending at drafting. Do not claim success until logs are read.

## Proposed public comment

@zambodotdev — thank you. We followed the downstream-only approach and kept acceptance separate from the upstream verdicts.

In a pinned synthetic SAC lab, the same signed acceptance fails against a different agreement revision; a missing acceptance is UNKNOWN, not REJECTED; an executor-signed inner claim and a substituted delivered output are withheld. A Go/DSSE/OPA composition with custom glue and our Python research implementation each matched all eight shared oracle cases. We do not infer a functional gap from that result.

We also ran AMEP's unmodified reference verifier at 9547a58: 785/785 committed single-packet vectors, and 7/7 stateful sequences (20 steps). In three separate synthetic boundary cases, acceptance alone was insufficient even where AMEP preserved a correctly blocked action with no effect receipt. The native outcome remains unchanged.

Separately, we ran AMEP's native AP2 column generator at the pinned revision with --check: both committed files reproduced byte-identically (22 + 11 payment rows), and the fixture and column hash prefixes match the joint working draft. This is a reproduction of your AMEP column, not a new verifier or acceptance column.

Reproduction and scope:
- Native AP2 AMEP reproduction: https://github.com/PayGodCloud/paygod-release/actions/runs/49019929230
- SAC comparison: https://github.com/PayGodCloud/paygod-release/actions/runs/49012372432
- AMEP and downstream boundary experiments: https://github.com/PayGodCloud/paygod-release/actions/runs/49013689250
- Source: https://github.com/PayGodCloud/paygod-release/tree/ae18fa255071c94ecea4528ef7847e261486245f/interop/service-acceptance

One focused review question: for an optional downstream claim, would you consider the specific effect receipt digest plus delivered output digest, agreement revision/digest and transaction context sufficient as the binding surface, assuming the recipient separately establishes the acceptor's authority and expected context? What additional negative case would you require?

These are synthetic lab results. AMEP's AP2 column has now been reproduced; the other AP2 column results remain upstream-reported in this reply. No same-fixture signed acceptance is established. No payment authority, settlement, production trust, independent replication, or agreed extra column is claimed. We are not requesting changes to the joint note or its publication schedule.

## Before posting

Human review of wording and exact links; preferably reproduce a selected case from the pinned source independently. Do not describe AMEP conformance results as integration tests or claim independent verification by a different institution. Do not equate signed synthetic output linkage with actual delivery. No external comment has been submitted.
