# Software architecture — WEB-02 onward

Companion to [ARCH-01](SEMANTIC_EXPLORATION_CONTRACT.md), not a replacement. Maintainer approved this direction for [WEB-02A #49](https://github.com/crazysal/us-economic-observatory/issues/49): **static-deployable, not statically authored**. Build one cumulative application by vertical slices; a different topic must not require a new frontend. WEB-01 remains a reference publishing experiment. No public deployment or additional data clearance is implied.

## System and dependencies

```text
Frozen research / integrated definitions + reviewed publication ledger
        |
        v
Python publication gate (build_publication.py)
        |
        v
ARCH-01 resolver (check_architecture.py) -> build_app_evidence.py
        |                                      ^
        |                                authored questions/recipes/aliases
        v
Manifest + versioned browser-safe evidence JSON
        |
        v
StaticEvidenceProvider  [future: HTTP provider implementing same interface]
        |
        v
EvidenceProvider port -> investigation/query state -> React features
        |                                              |
        +---------------- validated results ----------> chart / table / source
```

- React + strict TypeScript, Vite, React Router: client-interactive exploration, simple static hosting, typed props, scoped components. Vite produces `dist/`; relative asset paths and hash routes permit subdirectory hosting without server rewrite rules. Next.js static export is viable for future SEO-centric curated publishing, but a server-rendered shell is not needed today; changing the shell need not change the domain/provider contracts ([Vite deployment](https://vite.dev/guide/static-deploy.html), [Next static export](https://nextjs.org/docs/app/guides/static-exports), [HashRouter](https://reactrouter.com/api/declarative-routers/HashRouter)).
- Native CSS and shared tokens. One lazily loaded Vega-Lite renderer receives reviewed values and exact interval labels; no chart-specific economic transforms. Declarative specifications support later embedding/export; assess mobile load and fidelity as chart types grow ([Vega-Lite](https://vega.github.io/vega-lite/docs/)).
- Zod runtime schema + inferred TS types at external boundaries; Python remains the economic/publication authority. Python and TS cross-language consistency is tested on actual ARCH-01 cases instead of maintaining a second economic engine. No Redux, query library, microservices or generic plugin framework without a real need. Promise-based provider methods allow future network implementations without changing view components.
- Local URL query state holds validated `investigation/v1` recipe; transient search and focus state stays in React. A share URL encodes recipe version, evidence release, metric ID/version, exact selected year/anchor, operator and alignment. No user-identifying data, external URLs or executable content in recipes. WEB-02A established the single selection; WEB-02B composes up to 24 ordered selections in the same recipe. The URL remains authoritative; search, replacement target, focus and expanded card state are transient. Each card has independent period and anchor selection. Exact duplicate selections are rejected; a measure may appear more than once with different windows. In WEB-02B, editing a curated recipe removes its original question framing. [WEB-03-00](EXPERIENCE_SPEC.md#interpretation-lifecycle-fail-closed) proposes retaining question context while separately checking reviewed answer applicability; not implemented in WEB-02B. The provider checks exact endpoint and anchor intervals, not units or population equivalence. Later short links must retain the canonical recipe and immutable release. Do not silently restate a saved investigation.

## Boundaries and files

| Boundary | Owner |
|---|---|
| Evidence / values / source rights | Existing research, config, publication and replay modules. No copying source CSV into deployed assets. |
| Projection | [build_app_evidence](../tools/build_app_evidence.py): builds default-deny publication bundle, uses reference resolver for every level and earlier anchor, exports only allowed results and narrow metadata/statuses. |
| Content | [web/content/explorer.json](../web/content/explorer.json): authored plain-language questions, related IDs, pinned curated recipes and labels/aliases referring to stable IDs, no numerical prose or claims hardcoded in JSX. |
| Domain | `web/app/src/domain/`: recipes, contracts, composition transitions, selected-result exports, display reasons. |
| Data access | `web/app/src/data/port.ts`: async typed evidence API. `provider.ts`: implements manifest/bundle loading, validation, search, capabilities, guarded selection and alignment. Only this module fetches data. |
| App | `src/app/` composition root and routing, `src/features/explorer/` orchestration/discovery/investigation UI; loadInvestigation resolves the ordered recipe and loads detail through the provider port; shared evidence format helpers and visualization. Extract more UI primitives only when WEB-02B/03 reuse requires them. |
| Checks | Python tests and reference cases; app Vitest contract tests; Playwright production-build journeys and CI review artifacts. |

`app-releases/v1` lists release IDs, exact cutoffs and asset names; `app-evidence/v1` has release ID, cutoff, narrow catalog, reviewed selection results (with source refs and field IDs), cleared source metadata and authored content. Generated assets in `web/app/public/evidence/` and `dist/` are ignored. Build excludes research data, audit ledger, internal metadata, restricted numeric/comparison/locator values, and raw files. Safe catalog fields are integrated IDs, short project-authored labels, domains, period bases and slot/disposition pairs; no raw values, notes, source URLs or unreviewed lineages. The six preapproved definitions/sources retain scope and precise attribution. This narrow metadata projection is the only added exposure, not a new source/field or claim approval. Before public deployment separately review catalog labeling, license/rights and claim scope.

Current publication supports 42 reviewed levels, 81 distinct strictly-earlier-anchor percent-change selections (the original 101 comparison *fields* include duplicates and same-anchor zero fields not valid recipe selections), 152 catalog definitions and 6 measures with approved numeric results. Incomplete results remain typed null; absent is not zero. The generator calls the reference resolver; it does not recompute changes. The provider selects numeric results by exact recipe key and uses only the projected metadata for denied requests, including precomputed denied comparison statuses. Operators beyond reviewed levels and percent changes are not enabled. Alignment is time-only, not economic equivalence. Actual observation/anchor intervals, status, unit, cutoff, source and lineage remain in results. Current release is v2026.12; no fetching from an external source at runtime. Generated bundles are approved slices, not full native series; year labels are selected-period aliases rather than CY totals.

## Evolution and build

See [app runbook](../web/app/README.md) for exact commands. Use Node 24 and Python 3.12 (Node minimum in package.json), pinned npm package versions and lockfile. CI checks only, no deployment or PR approval. Build assets are local, no runtime CDN or secret/API key. Retain evidence versions independently of app version. To add a future vintage: approve research and publication separately, generalize the existing reference resolver/publisher's current release-specific restriction, emit another versioned bundle & manifest, keep old bundles and validate replay; no existing asset rewrite. At M2/M3 define immutable release storage and upgrade/revision behavior.

WEB-02B implements multi-selection editing, independent eligible windows, curated entry and related perspectives, shareable recipe and selected-evidence export. The generator and provider reject any curated recipe containing an uncleared selection or invalid related ID. The curated question and description are prompts, not new empirical claims. Alignment is explained at workspace level; values remain in separate cards, with existing chart/table/source components available on demand. There is no mixed-unit plot, derived cross-measure statistic or causal claim. The share link carries the complete recipe; `investigation-export/v1` contains that recipe, cutoff, alignment, exact selected results, definitions and selected source records; CSV represents the same selections as rows with source JSON and lineage. It excludes chart histories and suppresses denied evidence. No import/upload or external API in this increment. WEB-03: evolve four logical experience responsibilities (indicator knowledge, composition, editorial investigation intent, presentation), then test qualitatively different capital/work/talent/physical-demand story with localized evidence gate. [Experience direction](EXPERIENCE_SPEC.md) and [roadmap](PRODUCT_ROADMAP.md#web-03--four-vertical-evolution) describe proposed UI/state boundaries; ARCH-01/current `investigation/v1`, provider and publication semantics are unchanged by the design foundation. C1/B3/A2 will review any necessary schema/projection/method extensions separately. Test with ordinary readers before expansion, checks do not constitute reader testing. Larger app: HTTP backend can implement provider, offload approved expensive queries, use database/cache only for scale or new persistence; typed normalized external source adapters after rights review; persistent user investigations, social/curated feeds and subscriptions require separate product, integrity, authorization/privacy/moderation and operational design. No assumption that desktop components transfer unchanged to native mobile, but domain/API/content interfaces should.

Git: create short-lived work branch from accepted dev, reviewed feature -> dev then delete completed branch after verifying latest head matches merged PR and there is no open dependency. Preserve main and dev; milestone promotion by normal merge, no auto-release. Enable automatic deletion only if long-lived branches are protected; connector lacks deletion and settings operations. See [workflow](REVIEW_AND_RELEASE.md) and [GitHub docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches).


### WEB-03-A2 topology metadata projection

The same asynchronous provider exposes optional `getIndicatorTopology(release)` and `getRelatedIndicators(ref)` read methods. `indicator-topology/v1` is a release-pinned optional field in the existing app pack, with stable group/relationship IDs and versioned participants; no canonical evidence or `investigation/v1` changes. `tools/build_indicator_topology.py` verifies the accepted textual input ledger hashes, projects safe group membership (not raw input keys, hypothesis assessments or comparison values) and validates separately authored relation records against the already cleared claim dependencies. TypeScript strict schemas and provider validation reject unknown/duplicate refs, invalid semantics or uncleared dependencies. A pure domain function projects selected layers into distinct undirected pairs and connected components for exploration; directional/joint definitions remain intact in the registry. No empirical all-pairs computation, graph database, new library, or inference from graph paths. Legacy packs remain supported. See [experience decision](EXPERIENCE_SPEC.md#a2-implementation-decision-catalog-topology-independent-of-economic-relationships) and [review journey](../web/app/README.md#catalog-topology-web-03-a2).
