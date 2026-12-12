# Connect / App Zone — AMEP fixture adapter

Research-only candidate, not an available Connect product, supported AMEP integration or installable Belloop/Gatekeeper Pack. This directory explores the original App Zone design goal of composable evidence reporters and connectors.

## Contract

Input: exact bytes of a synthetic AMEP test vector (not an arbitrary production packet), at most 1 MiB. Native reference source: https://github.com/stafordtituss/amep/tree/9547a58a984d64720cf098dbfbfb5cc6e39fe3bd. The adapter parses a restricted projection of invocation/effect IDs and claimed links while retaining the full bytes in base64 and computing SHA-256. The original test expectation inside the vector is not a verified outcome.

Output: `paygod-research-amep-vector-1` capture. Native verdict NOT_EVALUATED, issuer authenticity NOT_VERIFIED, acceptance UNKNOWN, payment authority false, settlement execution false. A reference_present field means a matching ID occurs in supplied data, not that it is authenticated. No keyset is obtained from the producer or automatically trusted.

Recipient-side integrity demonstration: verify_capture reconstructs the projection and capture from original bytes and checks an externally supplied SHA-256. A rehashed substituted capture fails against the original pin but can match a replacement pin: establishing the pin's provenance is outside this adapter.

## Reproduce

Use Python 3.11, no third-party packages for this adapter. In a clean workspace clone the pinned AMEP revision separately, set AMEP_SOURCE to its path, then run:

    python -m unittest discover -s interop/connect-amep -v

The fixture test additionally checks the Git blob ID from the pinned upstream source. This is simulated recipient provisioning, not independent institutional trust. CI exports a capture and separate fixture pin for inspection. Native AMEP verification is performed by the separate SAC native AMEP workflow, not by this adapter.

## Future pack contract (proposal)

An installable pack requires versioned schemas, explicit trust inputs, native verifier/version, source hashes, policy, negative tests, licensing and review metadata. This prototype covers only evidence capture and recipient pin integrity. It neither implements the original Gatekeeper installation format nor changes the public capabilities registry. No production route, payment, customer data or network ingestion.
