# Quality engineering and CI/CD roadmap

Scope: photogallery only. Coordinate standards with bifani/bifani.github.io and its docs/plans/quality-engineering.md. Preserve Thumbsup, current design, original media, disabled download UI and public artifact privacy boundaries. No direct master edits, no unapproved merges, no weakening of checks. Verify current master and open PRs before each iteration.

## Baseline (2026-12-07)

Master baseline: c3a308eda1ba106e47779a92beb75dd1f2241736.
Quality run 47760485002 and deployment run 47760484992 succeeded.
PR 35 diagnostics merged at 696ac855d0b2e274ec98e9e9986680237aa971fa. Post-merge quality run 47765676822 and deployment run 47765676751 succeeded.

Existing coverage: uv, locked pytest, prek, Ruff, actionlint, incremental cache fixture, 6185 local references across 23 pages, sitemap and metadata, Chromium lightbox test, Lighthouse. Public staging excludes cache database and hash manifest.

| Lighthouse scenario | Performance | Accessibility | Best practices | SEO |
| --- | ---: | ---: | ---: | ---: |
| Home desktop | 96 | 69 | 96 | 100 |
| Home mobile | 74 | 69 | 96 | 100 |
| All Around desktop | 98 | 80 | 96 | 100 |
| All Around mobile | 95 | 80 | 93 | 100 |

Source: PR 34 run 47712103343. Single local lab measurement, not production field data. Collect controlled repeated timings and cache-hit evidence before performance conclusions.

## Incremental backlog

- [ ] 01 Baseline and roadmap: compare actual CV conventions and record inventory and timings.
- [ ] 02 Tooling: align uv, prek, Ruff, pytest, Node lockfile and Makefile targets with CV; avoid redundant dependencies.
- [ ] 03 Test organisation: separate unit, integration, browser, accessibility, visual and fixtures; move build and reporting scripts with regression coverage.
- [ ] 04 CI/CD: reusable build via workflow_call, separate PR CI and master CD; preserve stable checks or coordinate migration; least privilege; build once per run and deploy exact validated artifact.
- [ ] 05 Cache and artifacts: retain incremental invalidation and public staging; measure transfer and build costs; grouped reports with bounded retention.
- [ ] 06 Browser: parameterized Playwright tests for every discovered album, lightbox loading, navigation, keyboard, disabled download; representative responsive tests; periodic cross-browser.
- [ ] 07 SEO: all generated pages, unique metadata, canonical, sitemap, robots, social images and internal links; preserve crawler policy.
- [ ] 08 Accessibility: pinned axe-core, homepage and albums, representative viewports; keyboard and focus; baseline then nonvisual remediation; no WCAG certification claim.
- [ ] 09 Visual regression: reviewed screenshots, deterministic fixtures, representative PR checks and extended periodic suite; no intentional design changes without approval.
- [ ] 10 Security: dependency audit, container scan, workflow security, action pinning and Dependabot review; agree severity policy before gating.
- [ ] 11 Performance: representative small, medium and large albums plus home, repeated Lighthouse lab runs, asset budgets and justified thresholds; advisory until stable.
- [ ] 12 Monitoring: post-deploy smoke checks, bounded propagation retry, periodic availability and external links; transient external failures advisory.
- [ ] 13 Final benchmark: comparable cold/warm runs, selective parallelism, cache and artifact review, documentation.
- [ ] 14 Shared code assessment: identify stable reusable validators, reporting and workflow components; propose versioned shared repository only after both projects converge and owner approves.

## Execution contract

PR CI: lint, unit, integration, shared build, public artifact validation, SEO, browser and mature blocking accessibility/security checks. Master CD: same blocking checks before deploy, then smoke tests. Scheduled/manual: extended browser matrix, visual checks, full Lighthouse, external links and scans. Do not treat skipped tests as passing.

Use GitHub Job Summary and grouped quality-report, visual-regression, performance-report, security-report and monitoring-report artifacts. Never expose source media beyond existing policy or cache internals in public artifacts.

Align Makefile targets with CV after inspecting its current implementation. Keep generators and project-specific tests independent. Do not modify the CV repository from this plan.

## Completion

All interventions implemented or explicitly deferred with rationale, green relevant CI, verified deployment, no open plan PRs, measured baseline comparison and limitations documented. Record PR and run IDs in linked PR descriptions or this plan. Stop for owner input on design, privacy, security policy, required settings or inaccessible tools. Do not merge while CI is pending or failed. Use expected head SHA and non-force updates.

## Verified progress (2026-12-07)

Gallery PR #54: PR run 47879717063 passed visual manifest comparison, accessibility baseline and Lighthouse. Master runs 47882681244 and 47882681229 passed quality, build and deployment; visual comparison and Lighthouse skipped on master. Extended browser and visual coverage, security, repeated performance benchmarks and live smoke verification remain unverified.

Keep composite backlog items unchecked until every acceptance criterion is verified. Successful deployment workflow is not evidence of live endpoint verification.

Branch migration (2026-12-07): the default branch is now `main`. Operational references to `master` in this plan refer to `main` going forward; historical evidence retains its original branch name. Cross-browser PR #56 (run 47892320869) passed PR CI and was merged; scheduled/manual coverage and post-merge deployment verification remain outstanding.

2026-12-08: PR #59 merged at b3121a1b; PR quality 48004133614, security 48004133604 (zero known vulnerabilities in audit logs), build 48004133685 succeeded. Post-merge quality 48005802315 and deployment 48005802389 succeeded. Live endpoint verification remains outstanding. Workflow security baseline introduced in a dedicated PR, matching Portfolio #54; findings, container scanning, pinning and severity policy remain open.

2026-12-08: workflow security PR #62 merged at 29ba26ee; zizmor run 48007128510 and post-merge quality 48008570193 succeeded. Deployment and finding triage remain outstanding. Container scanning baseline proposed for the digest-pinned Thumbsup image from build.yml, matching Portfolio #55 reporting.

2026-12-08: container audit PR #63 merged at c3c68e1b; Trivy run 48011894760 and post-merge quality 48013421054 succeeded. Deployment and finding triage remain outstanding. Actionlint baseline proposed matching Portfolio #56 (validated run 48013693377); lint errors are blocking.
