# Obligation lifecycle — proposed research roadmap (2026-12-12)

Status: research planning only; no new standard, product capability, endorsement, or Kernel ADR approved. Keep frozen evidence unchanged. No global stop-build: independent lanes may proceed without blocking each other.

## Observed baseline

- SAC: 61 unit tests; both Go/DSSE/OPA composition and Python SAC matched 8/8 normalized cases on identical reported evidence, anchor and oracle hashes. No observed verdict advantage for PayGodCloud in this corpus. See COMPARISON-RESULTS.md.
- AMEP native pinned source 9547a58a984d64720cf098dbfbfb5cc6e39fe3bd: 785/785 disk vectors; 7/7 state sequences (20 steps). Local CI, not an external institution. https://github.com/PayGodCloud/paygod-release/actions/runs/49013689250
- Synthetic AMEP/SAC boundary 3/3, join 5/5, recipient scope 4/4. Recipient trust is simulated; no actual delivery established.
- Separate PG-R-002 V13 local archive was re-extracted and rerun on Python 3.13.5, Node 22.16.0, cryptography 46.0.4 and jsonschema 4.26.0: 102 tests passed in 1.777 s. Local archive not yet an upstream CI artifact. SQLite tests are not distributed consumption or settlement proof. Multiprocessing fork warning observed.
- AP2 #402 follow-up candidate in AP2-FOLLOWUP-DRAFT.md, not externally submitted. The original AP2 joint fixture verdicts remain upstream-reported.

## Wider question

Under what conditions can heterogeneous, authenticated evidence satisfy a recipient-defined obligation and support assessment of a subsequent action, without treating historical acceptance as current authority or confusing decision with execution?

A candidate obligation model separates obligation identity and revision, parties and authority, required evidence, policy and reference time, historical assessment, and any explicitly scoped consumption rule. These are research requirements, not a claim of novel primitives. An evidence object may be reused for verification; exclusive entitlement consumption must be defined separately and only where the agreement requires it.

## Independent work lanes

| Lane | Next deliverable | Evidence / exit condition |
| --- | --- | --- |
| External review | Human-reviewed concise AP2 follow-up | Ask one technical question; no extra-column request or change to joint-note publication |
| Reproduction | Selected SAC and native AMEP case in a portable kit | Different operator/environment, fixed bytes and trust assumptions, report failures |
| Native AP2 join | Re-execute one pinned shared AP2 fixture with upstream tools | Preserve native judgments; explicit same-fixture binding; absent result remains unknown |
| Continuation | Reuse PG-R-002 V13 baseline; adversarial shared corpus and neutral comparison | Compare re-verification vs consumption, policy drift, stale state, concurrency and recovery; state-store trust explicit |
| Sector transfer | Synthetic software release, service milestone and industrial measurement cases | Same semantics with sector-specific acceptance criteria; no real funds or regulated claims |
| Product boundary | Maintain truthful Connect/Verify/Release capability flags | Public sandbox unchanged; no arbitrary evidence ingestion, MCP, payment authority or settlement |
| Pack ecosystem | Proposed Belloop policy pack contract and App Zone connector interface; HUP discovery later | Stable schema, test fixtures, version/pin, licensing and trust assumptions; no marketplace implementation claimed |

## Relation to original Belloop design

The original project specification defined OPA/Gatekeeper packs and Define → Enforce → Measure → Evidence → Improve → Publish, with App Zone and HUP as spec-first developer and registry concepts. Map future obligation policy profiles and evidence adapters onto that architecture only after a working minimal case. Do not imply that these original concepts exist in the current release repository or that HUP is operational.

## Decision rules

- Prefer upstream components if they meet the requirement. No replacement merely to make PayGodCloud proprietary.
- Do not make payment the proof of service acceptance or acceptance the proof of payment.
- Do not require exclusive consumption of all evidence. Test exclusive rights separately from reusable proofs.
- Compare against existing policy and state mechanisms before introducing a new primitive.
- Any proposed change to Kernel requires a separate ADR, measurements and human review. No merge, publication of PG-R-002, production access or external posting authorized by this note.
- Architectural proof gate remains unchanged at 0/10; successful research tests are not gate closure.
