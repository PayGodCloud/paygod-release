# Standards crosswalk — research candidate

Sources reviewed 2026-12-12: DSSE protocol v1.0.2 https://github.com/secure-systems-lab/dsse/blob/master/protocol.md ; SLSA v1.2 VSA https://slsa.dev/spec/v1.2/verification_summary ; in-toto Statement v1 as recorded in PORTABILITY.md. DSSE and VSA retrieved through public documentation after connector failure; source commits not pinned.

Reuse DSSE authenticated payload type and bytes, verify against recipient-configured keys, treat keyid only as a hint, parse the verified bytes. Use in-toto subject digest for software artifacts. VSA already supports verifier identity, policy URI/digest, input attestations, verification time and result. Do not relabel commercial acceptance as a SLSA level or claim novelty for these fields.

Comparison: A existing DSSE/in-toto plus native policy evaluation and VSA where applicable; B PayGod research composition. Same artifacts, trusted keys, policy revisions, context and time. Freeze expected results before execution. Cases: valid, wrong payload type, wrong trusted key, subject substitution, policy change, missing acceptance, revoked grant, historical replay. Measure native verdict preservation, reproducibility and integration cost. Prefer existing mechanisms if sufficient. No native interoperability run yet; no production or Kernel changes; no payment or settlement authority.
