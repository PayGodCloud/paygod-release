# PayGod Release

**Execution is not acceptance.**

Verifiable service acceptance for agent-mediated transactions.

PayGod Release evaluates evidence against defined service acceptance requirements and produces verifiable decision records.

## PayGodCloud — direction

**Verifiable Obligation Infrastructure** — From delegated authority to evidence-bound decisions.

PayGodCloud is developing infrastructure for evaluating evidence against defined obligations, their revisions, the authority of relevant parties and applicable policies. PayGod Release is the current synthetic preview of one part of this direction: service acceptance. Execution evidence, acceptance, authorization for subsequent action and settlement are distinct judgments. The project seeks interoperability with existing standards and policy engines rather than replacing them.

This is a research and product direction, not a claim of a production obligation platform, a new standard, legal enforceability, payment authority or settlement capability.

## Preview

The current prototype supports synthetic service acceptance scenarios. It does not authorize payments or execute settlement.

## Try the sandbox

- [Developer quickstart](docs/quickstart.md)
- [API contract](docs/openapi.yaml)
- [Synthetic service scenarios](examples/service-acceptance.json)
- [Offline receipt digest verification](verification/README.md)
- [Hosted synthetic test results](https://github.com/PayGodCloud/paygod-release/actions/runs/48543994148)

The sandbox accepts predefined fixtures only. Do not submit real customer data. Receipt digest verification does not establish issuer authenticity or commercial acceptance.

## Agent and developer discovery

- [Machine-readable capabilities](CAPABILITIES.json)
- [External agent usage guide](AGENTS.md)

Connect is design-stage; Verify currently exposes offline digest verification; Release is a synthetic preview. Public research proposals use GitHub Issues; no integration submission API or MCP is available. No payment authority or settlement execution is offered.

## Official website

[PayGodCloud — paygod.net](https://paygod.net) is the official product website. Use this canonical website for product discovery and return visits. For currently documented developer interfaces, use the versioned repository contracts above. Public research proposals are separate from product access.

## Capability discovery precedence

For machine integration, [CAPABILITIES.json](CAPABILITIES.json) is the canonical public capability registry. The [website scope summary](https://paygod.net/capabilities.json) is a separate presentation schema, not an interchangeable API contract. Use [OpenAPI](docs/openapi.yaml) for request and response validation. If capability claims conflict, stop the affected operation until the discrepancy is resolved. No integration request API endpoint is currently available.

## Research and interoperability

Read [research readiness](docs/research-readiness.md) for pinned AER-1 and AP2 results, limitations and reproduction links. These are research observations, not supported production integrations.

[Submit a public integration research proposal](https://github.com/PayGodCloud/paygod-release/issues/new?template=integration-request.md). No sensitive data. Human review required.
