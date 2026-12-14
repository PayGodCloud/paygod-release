"""Synthetic policy only. Context must be supplied by a trusted evaluator."""
from reproduce import digest
FIELDS = ("source_sha256", "bundle", "payment_index", "transaction_id",
          "agreement_id", "agreement_version", "agreement_sha256")

def evaluate(claims, expected, used=()):
    if not isinstance(expected, dict) or set(expected) != set(FIELDS):
        return "INVALID_CONTEXT"
    if not claims:
        return "MISSING_ACCEPTANCE"
    seen = set()
    decisions = set()
    for c in claims:
        if not isinstance(c, dict) or not isinstance(c.get("body"), dict):
            return "INVALID_CLAIM"
        b = c["body"]
        if digest(b) != c.get("commitment"):
            return "INTEGRITY_FAILURE"
        if any(k not in b or type(b[k]) is not type(expected[k]) or b[k] != expected[k] for k in FIELDS):
            return "CONTEXT_MISMATCH"
        ident, decision = b.get("id"), b.get("decision")
        if not isinstance(ident, str) or not ident or decision not in ("accept", "reject"):
            return "INVALID_CLAIM"
        if ident in used or ident in seen:
            return "REUSE"
        seen.add(ident)
        decisions.add(decision)
    if len(decisions) != 1:
        return "CONFLICT"
    return "AUTHENTICITY_UNVERIFIED"
