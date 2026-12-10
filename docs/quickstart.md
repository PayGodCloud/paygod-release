# Developer quickstart

The hosted sandbox accepts two predefined synthetic fixtures only. Do not send customer data, credentials or payment instructions.

Requires Python 3 and an internet connection for the initial request. Clone this repository and run the following from its root.

```sh
curl --fail --max-time 120 -H 'Content-Type: application/json' \
  -d '{"fixture_id":"missing-acceptance"}' \
  https://paygod-release-api.onrender.com/api/release/check
```

Expected: WITHHELD_NOT_RUN, kernel_executed false, receipt null.

```sh
curl --fail --max-time 120 -H 'Content-Type: application/json' \
  -d '{"fixture_id":"complete"}' \
  https://paygod-release-api.onrender.com/api/release/check > response.json
python3 - <<'PY'
import json, base64
from pathlib import Path
r = json.loads(Path("response.json").read_text())
assert r["status"] == "RESEARCH_DENY"
assert r["authority"] == "NONE"
assert r["settlement"] == "NOT_EVALUATED"
assert r["kernel_executed"] is True
Path("receipt.json").write_bytes(base64.b64decode(r["receipt_base64"], validate=True))
Path("receipt.sha256").write_text(r["receipt_sha256"])
PY
python3 verification/verify_receipt.py receipt.json --expected-sha256 "$(cat receipt.sha256)"
printf ' ' >> receipt.json
python3 verification/verify_receipt.py receipt.json --expected-sha256 "$(cat receipt.sha256)"
```

The first verification should exit 0 and the modified receipt should exit 1. The complete fixture deliberately produces a research denial, not approval. The digest from the same response checks consistency only; it does not authenticate the issuer. No payment or settlement occurs. The sandbox may be temporarily unavailable.

[API contract](openapi.yaml) · [Verification limits](../verification/README.md) · [Hosted CI evidence](https://github.com/PayGodCloud/paygod-release/actions/runs/48543994148)
