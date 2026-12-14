# Portability research candidate

Status: proposed, synthetic only. Chain CI at edd8c7c4931e5e4024fa9748bdc41030d6ebd7db reported success: https://github.com/PayGodCloud/paygod-release/actions/runs/49004664656 .

Reviewed in-toto Statement v1, source blob 630f773cb530fe5989fe2dbc30e7f73239cd943a: https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md . It binds immutable subjects by digest and identifies a predicate by URI. It does not establish commercial acceptance or trusted actor identity by itself.

Candidate mapping for software delivery: delivered artifact -> subject digest; agreement revision/digest, transaction, execution receipt digest, acceptance claim, authority snapshot digest, policy digest and evaluation context -> candidate predicate or references. Subject matching by digest alone does not establish these roles. No predicate URI or new standard is registered or asserted.

Prefer existing envelope and verification mechanisms. DSSE source retrieval failed in this review; DSSE and SLSA comparison remain pending. No interoperability execution claimed.

Recipient must independently obtain trust roots, policy and snapshot pins, executor identity and evaluation time. A historical assessment digest alone is not authenticity, semantic replay, or current eligibility. Do not infer payment or settlement authority. Keep native upstream verdicts unchanged.

Next: compare existing predicate/envelope mechanisms, then test a pinned portable fixture with negative context substitution and independently supplied trust inputs. No Kernel or production changes.
