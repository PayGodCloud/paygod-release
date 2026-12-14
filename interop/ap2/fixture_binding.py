"""Extract an UNVERIFIED transaction claim from the pinned fixture."""
import base64
import hashlib
import json
import sys
from pathlib import Path
from check_upstream import inspect
from binding import evaluate
from reproduce import digest

SHA256 = "70626262730fd4e057fb49aa5a404268f8e8192d6b1d3b0f460d3eb5c4a63a05"

def run(raw):
    source = inspect(raw)
    if source["sha256"] != SHA256:
        raise ValueError("SHA-256 mismatch")
    bundle = json.loads(raw)["bundles"]["sdk-within"]
    chain = bundle["chains"][0]
    ids = []
    for part in chain.split("~"):
        if not part or "." in part:
            continue
        disclosure = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
        value = disclosure[-1]
        if isinstance(value, dict) and value.get("vct") == "mandate.payment.1":
            ids.append(value["transaction_id"])
    if len(ids) != 1 or not isinstance(ids[0], str) or not ids[0]:
        raise ValueError("Ambiguous transaction claim")
    agreement = {"id":"synthetic-agreement", "version":"1", "terms":"synthetic service acceptance"}
    ctx = dict(source_sha256=SHA256, bundle="sdk-within", payment_index=0,
               transaction_id=ids[0], agreement_id=agreement["id"],
               agreement_version=agreement["version"], agreement_sha256=digest(agreement))
    def claim(context):
        body = dict(context, id="synthetic-1", decision="accept")
        return {"body":body, "commitment":digest(body)}
    c = claim(ctx)
    cases = {"missing": evaluate([], ctx), "matching":evaluate([c],ctx),
             "wrong_transaction":evaluate([c],dict(ctx,transaction_id="other")),
             "wrong_agreement":evaluate([c],dict(ctx,agreement_version="2")),
             "reuse":evaluate([c],ctx,{"synthetic-1"})}
    expected = {"missing":"MISSING_ACCEPTANCE","matching":"AUTHENTICITY_UNVERIFIED",
                "wrong_transaction":"CONTEXT_MISMATCH","wrong_agreement":"CONTEXT_MISMATCH","reuse":"REUSE"}
    if cases != expected:
        raise AssertionError(cases)
    return {"context":ctx,"transaction_authenticity":"NOT_VERIFIED",
            "agreement_origin":"SYNTHETIC","cases":cases,"authority":"NONE","settlement":"NOT_EVALUATED"}

if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]).read_bytes()),indent=2,sort_keys=True))
