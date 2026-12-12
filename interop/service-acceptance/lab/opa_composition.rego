# Synthetic corpus only. Facts come from the Go process in the same trusted CI job.
package sac_composition
import rego.v1

acceptance(p) := "UNKNOWN" if {
    p.native.native_signature_verification == "NOT_APPLICABLE"
} else := "INVALID_EVIDENCE" if {
    p.native.native_signature_verification != "VERIFIED"
} else := "INVALID_EVIDENCE" if {
    p.native.application_type_check != "MATCH"
} else := "INVALID_EVIDENCE" if {
    not p.native.inner_facts.snapshot_pin_matches == true
} else := "INVALID_EVIDENCE" if {
    not p.native.inner_facts.root_signature_valid == true
} else := "INVALID_EVIDENCE" if {
    not p.native.inner_facts.claim_signature_valid == true
} else := "CONTEXT_MISMATCH" if {
    not p.native.inner_facts.claim_context_matches == true
} else := "INVALID_EVIDENCE" if {
    not p.native.inner_facts.grant_scope_matches == true
} else := "AUTHORITY_INACTIVE" if {
    not p.native.inner_facts.grant_active == true
} else := "CONTEXT_MISMATCH" if {
    not p.native.inner_facts.artifact_digests_match == true
} else := "ACCEPTED" if {
    p.native.inner_facts.claim_outcome == "ACCEPTED"
} else := "REJECTED" if {
    p.native.inner_facts.claim_outcome == "REJECTED"
} else := "UNKNOWN"

role_ok(p) if {
    p.native.inner_facts.policy_pin_matches == true
    p.policy.schema == "sac-role-policy-v1"
    p.policy.require_distinct_actor == false
}
role_ok(p) if {
    p.native.inner_facts.policy_pin_matches == true
    p.policy.schema == "sac-role-policy-v1"
    p.policy.require_distinct_actor == true
    p.executor != ""
    p.acceptor != ""
    p.executor != p.acceptor
}

eligible(p) if {
    acceptance(p) == "ACCEPTED"
    role_ok(p)
}

continuation := "WITHHOLD" if {
    not eligible(input.current)
} else := "WITHHOLD" if {
    input.prior != null
    not eligible(input.prior)
} else := "REASSESS" if {
    input.prior != null
    input.prior.policy_pin != input.current.policy_pin
} else := "CURRENT_EVALUATION_REQUIRED"

prior_acceptance := "NOT_APPLICABLE" if {
    input.prior == null
} else := acceptance(input.prior)

result := {
    "acceptance": acceptance(input.current),
    "prior_acceptance": prior_acceptance,
    "continuation": continuation,
    "payment_authority": false,
    "settlement_execution": false
}
