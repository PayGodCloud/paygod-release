# Public evaluation readiness — 2026-12-11

PayGod is ready for public prototype evaluation, not production payment authorization or settlement. Canonical website: https://paygod.net. Website deployment dpl_2JRvfD3oYoGU5v8fE4wdGNJvs1Yg: seven HTTP 200 responses and exact source-content equality at 1e43d82b53917cc4fa7b92bb49d583284917f669. Public CI at 65bc4b800f6f9f9811d6550d6e8a2f315cda6cda: 3/3 successful (website build, hosted synthetic service check, receipt verification). See [deployment record](../site/DEPLOYMENT.md).

## Evaluate independently

1. [Developer quickstart](quickstart.md): run the two predefined synthetic fixtures only. Missing acceptance must withhold execution; complete fixture deliberately returns a research denial.
2. [API contract](openapi.yaml): inspect request and response boundaries.
3. [Offline verification](../verification/README.md): reproduce matching and modified-byte tests with Python 3. Choose an expected digest through your own trusted channel. A producer-supplied digest does not authenticate the issuer.
4. Report reproducibility failures and scope limitations through the public repository issue tracker. Do not submit secrets, customer data or payment instructions.

## Scope

Connect, Verify and Release are independently adoptable design directions. Current public evidence supports synthetic service acceptance examples and offline digest verification only. External adapters, independent trust providers, live MCP, browser E2E, external recipient conformance and commercial readiness are not established. No payment authority, settlement execution, certification, partnership or uptime guarantee is claimed. Independent evaluation is invited, not asserted to have occurred.
