> **Archived status snapshot:** This plan records checks verified on 2026-12-09. Its workflow inventory and outstanding items have not been revalidated against the current `main`; treat them as historical evidence, not confirmed current status.

# Lean CI/CD and repository simplification

Approved 2026-12-08. Supersedes the previous enterprise-style roadmap. Preserve design, public/private boundaries, original media, existing deployment semantics and reproducible builds. Work through PRs; merge only after relevant checks pass.

## Essential checks

- Both: locked dependencies, lint and unit tests, build, internal links/resources, public artifact validation, representative browser smoke, deployment verification.
- Portfolio: canonical YAML/schema, public/private separation, public three-page CV and downloadable preview.
- Gallery: original media integrity, incremental cache correctness, public staging and lightbox/download UI behavior.

## Verified status (2026-12-09)

- `main` is `034507a2a12a971cff75c5e4e71e3d97e74975ea` after merging PRs [#69](https://github.com/bifani/photogallery/pull/69) and [#70](https://github.com/bifani/photogallery/pull/70), both with passing required checks.
- The PR #70 build [#48291216671](https://github.com/bifani/photogallery/actions/runs/48291216671) passed in 243 seconds; its quality checks passed in 64 seconds.
- The post-merge [publish run #48292005962](https://github.com/bifani/photogallery/actions/runs/48292005962) passed: 279 seconds for build and 34 seconds for deployment. Its Pages artifact upload succeeded.
- The manual [extended audit #48292044783](https://github.com/bifani/photogallery/actions/runs/48292044783) passed in 569 seconds, including visual comparison and Lighthouse. Pages artifact upload was correctly skipped for the audit.
- Previously measured simplified PR and post-PR #68 build/deploy times were 298 seconds, 311 seconds and 26 seconds respectively. These observations do not by themselves establish a performance improvement; full media rebuilds are excluded from the target.
- The #68 run hit the uv and incremental gallery caches but missed the Playwright browser cache. Cache effectiveness still needs a comparable warm-cache run.
- In the inspected #68 gallery run, Thumbsup took 144 seconds, the incremental fixture 2 seconds and Chromium lightbox smoke 95 seconds. These timings identify candidate cost centers, not guaranteed savings.
- The annual schedule’s build previously excluded the Pages artifact needed by deployment. PR #70 removed that exclusion; its post-merge push build uploaded and deployed the artifact successfully. The annual cron itself has not run yet.
- The seven workflows, seven Python scripts, four test files, Makefile, lockfile and README were inventoried. Local `make check` passed: lockfile, prek and all 3 tests. The full Docker/Thumbsup build and extended audit were verified in GitHub Actions, not locally.
- Build, PR validation, dependency quality, security/media audit, extended browser QA, benchmark and deployment have distinct entry points. Their responsibilities overlap only where an explicit build is shared; no workflow consolidation beyond PR #69 has been applied yet.

## Simplification

- [x] Inventory workflows, scripts, tests, dependencies and build targets; record available runtime measurements.
- [x] Consolidate expensive security audits and reserve extended browser, accessibility, visual and Lighthouse checks for audit runs; retain the Chromium lightbox smoke test.
- [x] Cache Playwright browser binaries and measure the remaining fixture cost.
- [x] Keep the incremental media fixture in PR/extended builds while avoiding a redundant run in deployment builds (PR #69).
- [x] Allow the scheduled annual publishing workflow to upload its Pages artifact; keep pull requests and extended audit builds from publishing. The post-merge publishing run passed; the annual schedule remains unobserved until January.
- [x] Verify the post-merge CI, deployment, extended audit, visual/Lighthouse checks and live gallery.
- [x] Document local public-site build steps, manual audits and cache invalidation.
- [x] Check references to gallery scripts and direct dependencies; no safe removals were found.
- [ ] Reduce principal workflow entry points toward CI, deployment and audit without combining unrelated schedules or adding conditional orchestration.
- [ ] Confirm Playwright cache effectiveness with a warm-cache run and remeasure ordinary PR and deployment durations.
- [ ] Simplify build/cache setup only where new measurements demonstrate redundant work; preserve original media, source-hash invalidation and public output validation.

## Outstanding

- PRs #69 and #70 were merged after their required checks passed; post-merge publishing and extended audit runs succeeded.
- Dependabot PRs #60 (`actions/checkout` 7) and #61 (`pytest` 9.2.0) remain open with passing required checks. Neither is superseded by `main`; review and merge them separately under the repository's normal policy.
- The annual schedule itself has not yet fired; its next occurrence is 2027-01-01. The equivalent post-merge push path uploaded and deployed the Pages artifact successfully.
- Do not merge further implementation PRs until their checks pass and the owner explicitly authorizes the merge.

Target: ordinary PR around two minutes, warm deployment around three minutes where feasible; full gallery rebuild excluded. No new shared repository, complex severity policy, PDF/UA program, performance budgets or periodic monitoring infrastructure. SHA pinning remains a maintenance practice, not a separate expansion project.

## Historical evidence

Previous roadmap retained in Git history (blob f8d781dc29d5e6dee4b0bbff9c0ba48dd76cf5ea). Do not resume its backlog automatically.
