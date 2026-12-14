# External contribution path — 2026-12-12

Status: research coordination record. Not an external submission, agreed collaboration, product release, or Kernel ADR. Preserve frozen evidence. The workstreams below may progress independently.

## Evidence ledger
- AP2 #402 initial comment https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653309272 ; direct feedback https://github.com/google-agentic-commerce/AP2/issues/402#issuecomment-7653447324. Last inspected 2026-12-12. Keep downstream acceptance separate, revision-bound, transaction-bound, signed by acceptor, delivered-output digest, missing = unknown. No new reply observed after that feedback in the returned thread.
- Joint working draft blob d88eb59c986da8ee4a247912dbb7324e166c0160, section 6: independently settled amount and presented-set completeness are separate limitations. SAC addresses neither by itself. Do not request additional column or delay DOI.
- SAC A/B: 8/8 each on frozen synthetic corpus, no demonstrated functional advantage. Reviewer kit run 49014819022: same-organization CI reproduction, not independent replication.
- Connect 13/13 capture tests, 8/8 native boundary cases (4 native results, 4 not run); https://github.com/PayGodCloud/paygod-release/actions/runs/49019161952.
- Measurement source 8be4662f45255f170d47c4226d67e3391826e5f8; run https://github.com/PayGodCloud/paygod-release/actions/runs/49019422148 ; artifact https://github.com/PayGodCloud/paygod-release/actions/runs/49019422148/artifacts/16635754323. 4 fixed synthetic vectors x 30 paired measurements = 240 timed executions; native verdict preserved across all comparisons; 7/7 policy cases all WITHHOLD. Python 3.11.18, OPA 1.0.0, Linux CI. Paired median added latency 0.355924–0.529036 ms. Capture/source sizes 3914/2576, 4931/3393, 3179/2078, 3542/2298 bytes; approximately 45–54% added bytes. OPA CLI single observations 13.678726–14.357892 ms, includes process startup. Not a production benchmark or proof of lower integration cost. Policy is intentionally withholding-only; not a positive release case.

## Contribution matrix

| Priority | Destination | Useful contribution to them | Internal deliverable | Exit evidence |
|---|---|---|---|---|
| P0 | AP2 #402 / Brennan | Answer feedback with revision substitution, absent acceptance, wrong signer, output substitution | Concise reply candidate AP2-FOLLOWUP-DRAFT.md; link pinned reproduction | Human review, one focused question, no new standard or column request |
| P0 | AMEP / Staford | Reproduce native AP2 column on their fixed fixtures; report divergence if any | AP2 native AMEP reproduction workflow at 477d13190971ea7ed34f1d8cc3122a29970b3178 | Native --check passes, both file hashes, three fixture hashes, exact selected payment; comparison to joint-note pins before claiming same corpus |
| P1 | AER-1 / Brennan | Selected same-fixture record check, preserving native applicability | Inspect published join and supported verifier entry point; reuse existing adapter if possible | Actual run on matching evidence, not separate AER-1 fixture or reported row |
| P1 | APAF-1 / nmatt1 | Audit one reported row using public fixture and documented checks | Recompute checkable digests and explicitly name non-reproducible parts | Distinguish public row audit from execution of production verifier |
| P1 | CCS / Correctover | Reproduce published checker and clarify integrity / key / policy boundaries | Pin exact corpus and dependencies; record outcomes | Native reproducibility; never infer authenticity or acceptance |
| P1 | Independent reviewer | Portable small test with original bytes, expected result and explicit failure report | Reviewer kit plus Connect capture case | Different operator/environment with signed or public observed report; CI not independent |
| P2 | OPA / in-toto / DSSE | Reusable minimal example only if requested or a reproducible upstream gap exists | Policy and envelope example; neutral A/B and negative cases | Existing contract, minimal scope, tests, maintainer feedback; no artificial dependency |
| P2 | ACP / x402 | Explore contextual acceptance and replay boundaries on native examples | Read current specs and repository issues first | Specific documented gap and reproducible example before contacting |
| P2 | Sector transfer / Belloop | Compare reusable evidence capture with genuinely different source | DevOps then industrial measurement; sector-specific policy | Same boundary contract, independent semantics, positive and negative corpus |

## Decision protocol
1. Read native source, issue, and exact artifact revision.
2. Define what the other project gains; use its terminology and existing interface.
3. Freeze expected results and test native implementation first.
4. Record revision, dependencies, fixture and output hashes, timing methodology, negative cases and limitations.
5. Prefer concise issue reply or reproduction report over PR. Fork only if a concrete contribution needs it. Request merge only for an upstream-owned problem, minimal diff, tests, license and maintainer guidelines; keep PayGod-specific glue in our own repo.
6. Report failure or non-applicability honestly. No cross-project agreement implied. External posts and PRs require scoped authorization; this record does not submit them.

Next immediate gate: verify native AP2 run, compare full hashes with cited column pins, then revise the reply with precisely observed scope. In parallel, keep the consumption / continuation workstream and pack-contract research open. Public website and Render stay unchanged, no paid upgrades. Architectural proof gate remains 0/10.
