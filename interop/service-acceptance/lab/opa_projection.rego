# Partial policy comparison only; no signature or trust-pin verification.
package sac_projection

import rego.v1

default present := false
present if { input.current.evidence.envelope != null }

default type_matches := false
type_matches if {
    present
    input.current.evidence.envelope.payloadType == "https://example.invalid/sac-lab/signed-claim/v1"
}

default output_matches := false
output_matches if {
    crypto.sha256(base64.decode(input.current.evidence.artifacts.output)) == input.current.anchors.context.output_digest
}

default role_satisfied := false
role_satisfied if { input.current.evidence.policy.require_distinct_actor == false }
role_satisfied if {
    input.current.evidence.policy.require_distinct_actor == true
    input.current.anchors.executor != input.current.anchors.context.acceptor
}

default grant_active := false
grant_active if {
    g := input.current.evidence.snapshot.body.grants["buyer-key"]
    t := input.current.anchors.now
    input.current.evidence.snapshot.body.as_of <= t
    t < input.current.evidence.snapshot.body.expires
    g.valid_from <= t
    t < g.valid_until
    not revoked(g, t)
}

revoked(g, t) if {
    g.revoked_at != null
    g.revoked_at <= t
}

default policy_changed := false
policy_changed if {
    input.prior != null
    input.prior.anchors.policy_pin != input.current.anchors.policy_pin
}

result := {
    "claim_present": present,
    "type_matches": type_matches,
    "output_matches": output_matches,
    "role_satisfied": role_satisfied,
    "grant_active": grant_active,
    "policy_changed": policy_changed,
    "signature_verification": "NOT_EVALUATED",
    "trust_pin_verification": "NOT_EVALUATED",
    "payment_authority": false,
    "settlement_execution": false
}
