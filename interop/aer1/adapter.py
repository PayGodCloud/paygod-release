"""Research adapter for one pinned public fixture; not a general verifier."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE = "c28e45d6d5ee4e532a1f2191e72fe2bccb70fe9d3ee746f54958f2e3e363dd6f"

def assess(path, executable):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != FIXTURE:
        raise ValueError("Outside pinned fixture scope")
    receipt = json.loads(raw)
    # Verify a private snapshot, not the caller-controlled original path.
    with tempfile.TemporaryDirectory(prefix='paygod-aer1-') as directory:
        snapshot = Path(directory) / 'receipt.json'
        snapshot.write_bytes(raw)
        snapshot.chmod(0o400)
        proc = subprocess.run([executable, str(snapshot)], capture_output=True,
                              text=True, timeout=30, check=False)
        if snapshot.read_bytes() != raw:
            raise ValueError('Verification snapshot changed')
    return {
        "receipt_sha256": digest,
        "receipt_id_claim": receipt["id"],
        "schema": receipt["receipt_schema_version"],
        "native_exit": proc.returncode,
        "native_stdout": proc.stdout,
        "native_stderr": proc.stderr,
        "native_status": "PASS" if proc.returncode == 0 else
                         "REJECTED" if proc.returncode == 1 else "ERROR",
        "issuer_authenticity": "NOT_EVALUATED",
        "agreement_binding": "NOT_EVALUATED",
        "acceptance": "MISSING_ACCEPTANCE",
        "authority": "NONE",
        "settlement": "NOT_EVALUATED",
        "release": "WITHHELD_NOT_RUN",
    }

if __name__ == "__main__":
    print(json.dumps(assess(sys.argv[1], sys.argv[2]), indent=2))
