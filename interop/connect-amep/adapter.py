"""Research-only adapter for committed AMEP test vectors.
Preserves source bytes; does NOT establish issuer authenticity, native verdict,
commercial acceptance, authorization, or settlement.
"""
import base64
import hashlib
import json
import re

MAX_BYTES = 1024 * 1024
SCHEMA = "paygod-research-amep-vector-1"
REVISION = "9547a58a984d64720cf098dbfbfb5cc6e39fe3bd"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def unique(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON member")
        obj[k] = v
    return obj

def parse(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("invalid source size")
    def reject(_):
        raise ValueError("nonfinite JSON")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)
    if not isinstance(obj, dict) or not isinstance(obj.get("packet"), dict):
        raise ValueError("not an AMEP test vector")
    packet = obj["packet"]
    effects, invocations = packet.get("effects"), packet.get("invocations")
    if not isinstance(effects, list) or not isinstance(invocations, list):
        raise ValueError("missing packet collections")
    def ids(items):
        values = []
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
                raise ValueError("invalid source ID")
            values.append(item["id"])
        if len(set(values)) != len(values):
            raise ValueError("duplicate source ID")
        return values
    inv_ids, effect_ids = ids(invocations), ids(effects)
    links = []
    for effect in effects:
        invocation = effect.get("invocation")
        if not isinstance(invocation, str):
            raise ValueError("invalid invocation reference")
        links.append({"effect_id": effect["id"], "invocation_id": invocation,
                      "reference_present": invocation in inv_ids})
    return {"invocation_ids": inv_ids, "effect_ids": effect_ids, "claimed_links": links}

def capture(raw):
    projection = parse(raw)
    return dict(schema=SCHEMA, source_format="AMEP_SYNTHETIC_VECTOR", source_sha256=sha(raw),
                source_base64=base64.b64encode(raw).decode("ascii"), projection=projection,
                native_verdict="NOT_EVALUATED", issuer_authenticity="NOT_VERIFIED",
                acceptance="UNKNOWN", payment_authority=False, settlement_execution=False)

def verify_capture(bundle, expected_sha256):
    result = dict(integrity="NOT_VERIFIED", issuer_authenticity="NOT_VERIFIED",
                  native_verdict="NOT_EVALUATED", acceptance="UNKNOWN",
                  payment_authority=False, settlement_execution=False)
    if not isinstance(expected_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",expected_sha256):
        return dict(result, integrity="MISSING_OR_INVALID_RECIPIENT_PIN")
    try:
        encoded = bundle["source_base64"]
        if not isinstance(encoded,str) or len(encoded) > 4*((MAX_BYTES+2)//3):
            raise ValueError("invalid encoded size")
        raw = base64.b64decode(encoded, validate=True)
        rebuilt = capture(raw)
        if json.dumps(bundle,sort_keys=True,allow_nan=False) != json.dumps(rebuilt,sort_keys=True,allow_nan=False):
            return dict(result, integrity="CAPTURE_MISMATCH")
        if rebuilt["source_sha256"] != expected_sha256:
            return dict(result, integrity="RECIPIENT_PIN_MISMATCH")
        return dict(result, integrity="MATCHED")
    except (KeyError,TypeError,ValueError,UnicodeError,RecursionError):
        return dict(result, integrity="INVALID_CAPTURE")
