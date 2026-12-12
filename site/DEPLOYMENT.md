# Website deployment reference

Canonical production domain: https://paygod.net. The public repository PayGodCloud/paygod-release, main, site/ is the canonical website source. The previous website is superseded, retained only for rollback/history.

2026-12-11 production deployment: `dpl_2JRvfD3oYoGU5v8fE4wdGNJvs1Yg`, READY, source website files from `1e43d82b53917cc4fa7b92bb49d583284917f669`. Preview `dpl_GcrkgkuAcKxTBbeYPKmNc7cEm7Xp` was verified before production redeployment. Direct preview promotion was rejected by Vercel because production target is required. Production alias paygod.net was verified against the new deployment. Seven production GETs returned HTTP 200 and exact text equality with the seven source files: index.html, integrations.html, developers.html, research.html, verify.html, architecture.html, capabilities.json.

Previous production deployment for rollback: `dpl_EjynktKfAxTMfSPjjSAUkgSysED2`. Do not use it as a development source. Website releases are independent of private engineering PRs and Render changes. Deploy only the allowlisted output of `python3 site/build.py`. Automatic Git-to-Vercel linkage is not verified; do not assume automatic deployment. Static public prototype only: no live API or MCP included, no payment authority or settlement, integration candidates are not partnerships. HTTP/content verification is not browser E2E or uptime certification.


## 2026-12-12 production v0.2
Deployment `dpl_EJEAj7AujAP1qnZA1CAXmrpu2Qvw` READY, production aliases include paygod.net and www.paygod.net. Source revision `ed56dbcd5dda5e9b442b3bb0a873d74a42f5788c`. All eight production GETs returned HTTP 200 and exact text equality with pinned GitHub source: index.html, integrations.html, developers.html, research.html, verify.html, architecture.html, capabilities.json, llms.txt. Preview HTML had only Vercel feedback script appended; production did not. Render contract unchanged; hosted synthetic check passed at source revision. Public issue template present; actual submission not tested. No automatic Git deployment or independent external reproduction claimed.
