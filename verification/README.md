# Receipt verification

Requires Python 3. No external dependencies.

```sh
python3 verification/verify_receipt.py receipt.json --expected-sha256 EXPECTED_DIGEST
```

Exit codes: 0 matching digest; 1 mismatch; 2 invalid input or unreadable file.

## Reproducible test

```sh
printf abc > vector
python3 verification/verify_receipt.py vector --expected-sha256 ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
printf x >> vector
python3 verification/verify_receipt.py vector --expected-sha256 ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

The first check succeeds; the second fails. [Public CI result](https://github.com/PayGodCloud/paygod-release/actions/runs/48543590691) also checks invalid digest rejection.

This test uses a standard byte vector, not a service receipt. Digest equality establishes byte integrity relative to the supplied commitment, not issuer authenticity, service acceptance, replay protection or settlement. Obtain the expected digest through a trusted channel; a digest supplied alongside the same untrusted file is not independent authentication.
