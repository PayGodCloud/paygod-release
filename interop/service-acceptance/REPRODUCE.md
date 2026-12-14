# Reproduce the synthetic portable acceptance experiment

Research only. No real identities, funds, payment authority or settlement execution.

Verified baseline: head 63a70d24eb36fbb927bd78f519a1b1446f5f65ab, CI https://github.com/PayGodCloud/paygod-release/actions/runs/49009619435 . Logs report 46 tests passed, seven Arm B matches and one unsupported case; evidence.json and anchors.json checksum checks passed. Artifact: https://github.com/PayGodCloud/paygod-release/actions/runs/49009619435/artifacts/16631214725 (expires 2027-03-12). Archive digest reported by GitHub: 5a3b3feb66bb9f376a324afef35a59486f75d74ba73f2b3b02473c169364b24b. The archive itself was not independently downloaded and hashed in this review.

Offline CLI candidate at head 9ed8c17d2e2fa83dd39271c318a76961d85e4dc4. CI result not yet observed when this document was authored.

From a checkout of that revision, in interop/service-acceptance/lab:

    python -m pip install -r requirements.txt
    python portable_fixture.py evidence > evidence.json
    python portable_fixture.py anchors > anchors.json
    python verify_portable.py evidence.json anchors.json
    python -m unittest discover -v

Exit 0 means eligible for assessment only; 1 withheld; 2 invalid input. The verification command does not generate keys or call the network. Dependency installation may need network access; transitive dependencies are not hash locked.

The fixture contains synthetic artifacts and uses public deterministic test keys. Separate anchors demonstrate an input boundary, not independent trust establishment. Real recipients must obtain trusted keys, context, policy and snapshot pins, executor identity and time independently. No trusted timestamp, consumption registry or external replication demonstrated. The restricted DSSE adapter is not a general DSSE implementation. The portable verifier is separate from the earlier comparison runner, which still reports STD-002 unsupported. Arm A remains unexecuted. Do not infer production readiness or a new protocol.
