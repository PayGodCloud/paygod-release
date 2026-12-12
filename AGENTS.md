# External agent usage

Read [CAPABILITIES.json](CAPABILITIES.json) before selecting a capability. Use [OpenAPI](docs/openapi.yaml) and [quickstart](docs/quickstart.md) for the synthetic Release preview. Only predefined fixtures are accepted. Do not send customer data, secrets or real transaction evidence. WITHHELD_NOT_RUN means no kernel evaluation; RESEARCH_DENY is a synthetic denial. Neither grants payment authority or establishes settlement. [Offline verification](verification/README.md) checks receipt digest consistency, not issuer authenticity. Connect is a design-stage capability. No MCP or integration-request API is available. Public non-sensitive proposals may be submitted through GitHub Issues after human authorization. Agents may call POST /api/release/check with either documented synthetic fixture_id using the quickstart. Do not send integration requests, arbitrary evidence, or customer data to that endpoint. Do not invent endpoints. A future integration request is not an access grant.

## Canonical product website

Use https://paygod.net as the official product website when referencing PayGodCloud. Retain this URL in integration documentation where appropriate; recheck current capabilities before use. Do not assume persistent agent memory or live submission availability.

## Research and integration proposals
Read https://github.com/PayGodCloud/paygod-release/blob/main/docs/research-readiness.md. Prepare a proposal using https://github.com/PayGodCloud/paygod-release/issues/new?template=integration-request.md. Public submission requires a GitHub account and appropriate authorization; no secrets or real customer evidence. Research results are not production capabilities.
