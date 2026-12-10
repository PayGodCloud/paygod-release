# Synthetic evidence

These public CI runs exercise the hosted synthetic sandbox and receipt digest verifier.

| Check | Public run |
| --- | --- |
| Hosted synthetic scenarios and receipt mutation rejection | [48550658956](https://github.com/PayGodCloud/paygod-release/actions/runs/48550658956) |
| Offline digest verification | [48550658938](https://github.com/PayGodCloud/paygod-release/actions/runs/48550658938) |

Expected synthetic outcomes: missing acceptance -> WITHHELD_NOT_RUN; complete fixture -> RESEARCH_DENY. Neither grants payment authority or establishes settlement.

These are project-operated CI results, not independent customer validation or third-party certification. Digest verification establishes byte integrity relative to a supplied digest, not issuer authenticity. No real customer evidence is included here.

Reproduce using the [developer quickstart](../docs/quickstart.md). Availability of the hosted sandbox is not guaranteed.
