# Lean CI/CD and repository simplification

Approved 2026-12-08. Supersedes the previous enterprise-style roadmap. Preserve design, public/private boundaries, original media, existing deployment semantics and reproducible builds. Work through PRs; merge only after relevant checks pass.

## Essential checks

- Both: locked dependencies, lint and unit tests, build, internal links/resources, public artifact validation, representative browser smoke, deployment verification.
- Portfolio: canonical YAML/schema, public/private separation, public three-page CV and downloadable preview.
- Gallery: original media integrity, incremental cache correctness, public staging and lightbox/download UI behavior.

## Verified status (2026-12-09)

- `main` is `fe9859d93edec5b91f6ac93fa9a6a83a573d46d8` after merging PR #69.
- The last measured simplified PR build took 298 seconds; the post-PR #68 deployment build took 311 seconds and the deploy job took 26 seconds. Full gallery rebuilds are excluded from the target.
- The #68 run hit the uv and incremental gallery caches but missed the Playwright browser cache. Cache effectiveness still needs a comparable warm-cache run.
- In the latest inspected gallery workflow run, Thumbsup took 144 seconds, the incremental fixture 2 seconds and Chromium lightbox smoke 95 seconds. These timings identify likely cost centers, not guaranteed savings.
- The scheduled 1 January publish workflow calls the regular build, but the build excluded scheduled events from uploading the Pages artifact required by its deploy job. Permit this artifact for the regular scheduled publish, while retaining the existing exclusion for pull requests and extended audits.
- The seven workflows, seven Python scripts, four test files, Makefile, lockfile and README were inventoried. Local lockfile validation and all 3 Python tests passed. A full Docker/Thumbsup build was not run locally.
- Build, PR validation, dependency quality, security/media audit, extended browser QA, benchmark and deployment have distinct entry points. Their responsibilities overlap only where an explicit build is shared; no workflow consolidation beyond PR #69 has been applied yet.

## Simplification

- [x] Inventory workflows, scripts, tests, dependencies and build targets; record available runtime measurements.
- [x] Consolidate expensive security audits and reserve extended browser, accessibility, visual and Lighthouse checks for audit runs; retain the Chromium lightbox smoke test.
- [x] Cache Playwright browser binaries and measure the remaining fixture cost.
- [x] Keep the incremental media fixture in PR/extended builds while avoiding a redundant run in deployment builds (PR #69).
- [x] Allow the scheduled annual publishing workflow to upload its Pages artifact; keep pull requests and extended audit builds from publishing.
- [ ] Reduce principal workflow entry points toward CI, deployment and audit without combining unrelated schedules or adding conditional orchestration.
- [ ] Confirm Playwright cache effectiveness with a warm-cache run and remeasure ordinary PR and deployment durations.
- [ ] Remove scripts, dependencies or validation only after repository-wide reference checks; preserve original media, source-hash invalidation and public output validation.
- [ ] Verify the scheduled/manual audit, CI and a live deployment after the workflow change.

## Outstanding

- PR #69 was merged on 2026-12-09 after its `build / build` and `quality` checks passed. The post-merge build and publish runs were still in progress at verification.
- Dependabot PRs #60 (`actions/checkout` 7) and #61 (`pytest` 9.2.0) remain open with passing required checks. Neither is superseded by `main`; review and merge them separately under the repository's normal policy.
- No scheduled gallery publish run was available to confirm the annual trigger. The corrected artifact condition is validated in the workflow source; the next scheduled/manual publishing run must verify the end-to-end path.
- Do not merge further implementation PRs until their checks pass and the owner explicitly authorizes the merge.

Target: ordinary PR around two minutes, warm deployment around three minutes where feasible; full gallery rebuild excluded. No new shared repository, complex severity policy, PDF/UA program, performance budgets or periodic monitoring infrastructure. SHA pinning remains a maintenance practice, not a separate expansion project.

## Historical evidence

Previous roadmap retained in Git history (blob f8d781dc29d5e6dee4b0bbff9c0ba48dd76cf5ea). Do not resume its backlog automatically.
