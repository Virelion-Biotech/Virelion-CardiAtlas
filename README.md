# Virelion-CardiAtlas

CardiAtlas is a Python library for representing and retrieving cardiac biomedical metadata, evidence, phenotypes, datasets, studies, samples, and provenance.


<!-- VALIDATION_PRODUCT_STATUS:BEGIN -->
## Validation and product completion status

**Reviewed 2026-10-14; implementation base `37f452b92c50`.** **Status: Metadata/schema/source checks; biomedical-claim curation incomplete.** This is an evidence-backed scope assessment, not a percentage-complete estimate or a declaration that the product is finished.

| Area | Current evidence / remaining gate |
|---|---|
| Software / operational checks | Automated test sources and CI definitions are present; this documentation audit does not report a new algorithm/data-validation run. |
| Scientific or domain evidence | The 0.9 audit records 142 tests, 82.10% coverage and 21 schema-checked references; live checks cover eight GSE153480 samples and six optical citations. GSE153480 subject IDs remain unresolved. Citation identity is not claim correctness. |
| Remaining for the declared product scope | Resolve required biological IDs and metadata ambiguities; curate graph relationships/claims with source-location evidence and contradiction review; benchmark retrieval/normalization accuracy against a reviewed corpus; qualify source refresh, persistence and consumer handoffs at intended scale. |

Evidence and limits: [repository report](validation/README.md). The [organization status index](https://github.com/Virelion-Biotech/Virelion-HeartTwin/blob/main/docs/STACK_VALIDATION_STATUS.md) separates software, numerical, data-readiness and empirical qualification. Code/schema execution or a completed download is not a substitute for endpoint-specific validation.
<!-- VALIDATION_PRODUCT_STATUS:END -->

## CPU audit (0.9.0 baseline)

The baseline audit predates the claim-persistence, retrieval and GSE132880 changes on the current feature branch. The branch's new tests and CI must pass before its updated implementation metrics are claimed.

142 local tests pass with 82.10% coverage. All 21 reference records pass runtime and JSON Schema validation. Reproducible source checks validate eight live GSE153480 samples and the bibliographic identity of six optical references. **GSE153480 still lacks explicit subject IDs and remains blocked for benchmark readiness.** Core graph citations and biological claim correctness remain incomplete. See the [audit and limits](validation/README.md).

## What it contains

- Typed records for studies, datasets, samples, markers, phenotypes, interventions, delivery platforms, therapeutic products, therapeutic evidence, and claims.
- Controlled cardiac terminology and identifier/label normalization.
- Evidence-linked relationships and contradiction-aware claims.
- Study/sample metadata ingestion and quality checks.
- Real PubMed/GEO metadata retrieval and live GEO Series (SOFT) reconstruction, using only the standard library.
- SQLite persistence, JSONL interchange, and a `cardiatlas.models` <-> `schemas/*.json` contract kept in sync by `scripts/generate_json_schemas.py`.
- A draft -> candidate -> verified -> deprecated release lifecycle (`cardiatlas.release_lifecycle`), with deterministic manifests, hashes, and readiness checks.
- CLI and Python APIs, including a small framework-agnostic facade (`AtlasAPI`) and a stdlib-only HeartTwin HTTP surface.

CardiAtlas stores metadata and derived records. It does not redistribute third-party source datasets unless their licenses permit it.

## Installation

```bash
pip install -e '.[test]'
```

## Quickstart: an in-memory session

```python
from cardiatlas import AtlasService

service = AtlasService.empty()
print(service.resolve("MI"))  # "phenotype:myocardial_infarction"
```

Or, framed as a small API facade for another repo to call into:

```python
from cardiatlas import AtlasAPI, AtlasService

api = AtlasAPI(AtlasService.empty())
print(api.health())
```

## Quickstart: a persistent, cumulative knowledge base (CLI)

Most CLI commands are ephemeral by default (nothing persists once the process exits) -- pass `--db path/to/atlas.sqlite` (or, for `load`/`search`/`context`/`export`/`release`, a required `db` argument) to accumulate a real, queryable knowledge base across separate invocations instead:

```bash
# Ingest one or more JSONL record bundles (and optionally a relations JSONL) into a store.
cardiatlas load atlas.sqlite data/examples/*.jsonl data/reference/cardiBench_evidence.jsonl data/reference/cardiac_datasets.jsonl --relations data/reference/core_relationships.jsonl

# Everything below now sees, and can add to, whatever's in atlas.sqlite.
cardiatlas corpus --db atlas.sqlite
cardiatlas search atlas.sqlite "cardiac fibrosis" --limit 10
cardiatlas context atlas.sqlite marker:postn --hops 1
cardiatlas explain marker:postn --db atlas.sqlite
cardiatlas release-check --db atlas.sqlite

# Fetch and persist in the same step.
cardiatlas pubmed "myocardial infarction single cell" --limit 10 --db atlas.sqlite
cardiatlas geo "heart myocardial infarction single cell" --limit 10 --db atlas.sqlite
cardiatlas reconstruct-geo GSE217494 --output ./bundles/gse217494 --db atlas.sqlite
cardiatlas reconstruct-study dataset.json samples.csv --output ./bundles/study --db atlas.sqlite

# Get everything back out again.
cardiatlas export atlas.sqlite everything.jsonl
cardiatlas export atlas.sqlite release.json --release-version 1.2.0
cardiatlas export atlas.sqlite candidates.json --benchmark-candidates
```

## HeartTwin HTTP deployment

A persistent Atlas can be exposed to HeartTwin without adding a web-framework dependency:

```bash
cardiatlas serve atlas.sqlite --host 0.0.0.0 --port 8420
# set CARDIATLAS_URL=http://<host>:8420 in HeartTwin
```

The server implements `GET /health`, search/context, partial-match retrieval, record explanation, claim listing/detail, dataset readiness, and graph-context reads under `/v1/atlas/*`. It exposes only read endpoints; claim edits and release promotion remain curator/CI operations. Its responses match HeartTwin's native CardiAtlas
adapter shape; optional request-local `records` are overlaid without changing
the persistent store. See `docs/HEARTTWIN_INTEGRATION.md` for the exact
request/response contract.

## Delivery platforms and market-access milestones

Delivery hardware/procedure systems are represented as first-class `delivery_platform`
records, separate from the therapeutic payload or product. Products may link to
platform IDs through `delivery_platform_ids`. A platform record can retain routes,
target tissues/cell populations, imaging guidance, measured or unmeasured
distribution/retention, reported complications, payload-specific compatibility,
manufacturing/reprocessing and regulatory events.

Products may also carry jurisdiction-specific `market_access_records`. Regulatory
consultation/submission/authorization, reimbursement, commercial availability and
post-market evidence are distinct status axes. The schema does not infer
authorization from submission preparation, reimbursement from a comparator price,
or efficacy from company-reported milestones.

The 2026-12-22 BioCardia/Baylor item is entered as company-reported, preclinical
delivery-platform intelligence. The payload, spatial distribution, myocardial
retention, complication rates and therapeutic efficacy remain undisclosed or
unreported in that announcement. See
[`docs/delivery-platforms.md`](docs/delivery-platforms.md).

## Release lifecycle

A release moves through an explicit, one-way state machine -- draft -> candidate -> verified -> deprecated (docs/release-checklist.md) -- backed by the same SQLite store:

```bash
cardiatlas release stage atlas.sqlite --version 1.2.0
cardiatlas release promote atlas.sqlite 1.2.0
cardiatlas release verify atlas.sqlite 1.2.0 --commit "$GITHUB_SHA" --ci-passed
cardiatlas release show atlas.sqlite 1.2.0
cardiatlas release list atlas.sqlite --state verified
cardiatlas release deprecate atlas.sqlite 1.2.0 --superseded-by 1.3.0
```

Every promotion/verification re-derives the release's record digest and separate relationship digest from what's currently in the store and refuses to proceed if it no longer matches what was staged -- so a `verified` release always reflects an exact, unchanged record and relationship set. Legacy lifecycle records without a relationship digest must be restaged. `verify` also requires an explicit commit SHA and confirmed CI status from the caller, since CardiAtlas has no way to observe either fact on its own.

## Versioned claims and evidence provenance

Claims use the independent `Claim` / `ClaimEvidence` contract (`schema_version=1.0`). Every citation records a stable evidence ID, a source locator (URL plus section/figure/table/paragraph locator), a short source excerpt, and a review status. `source_verified` describes a source-location check; `expert_reviewed` requires a reviewer identity. These statuses are not interchangeable with proof of a causal or therapeutic claim.

Claim revisions are stored in SQLite as immutable `(claim_id, version)` rows. The service returns the latest revision, and `claim_history` provides previous revisions. Release manifests lock the claim-set digest independently of record and relationship digests; promoting a changed claim set requires restaging the release.

```bash
# First load the evidence and metadata, then load claims (IDs are linked by exact string).
cardiatlas load atlas.sqlite data/reference/cardiatlas_gse132880.jsonl --relations data/reference/cardiatlas_gse132880_relationships.jsonl
cardiatlas claims-load atlas.sqlite data/reference/cardiatlas_gse132880_claims.jsonl

# Readiness must be earned from the study/sample metadata.
cardiatlas release-check --db atlas.sqlite
python scripts/evaluate_retrieval.py --output retrieval-smoke-results.json
```

The GSE132880 reference bundle is an eight-sample mouse cardiac-endothelial scRNA-seq metadata benchmark with four healthy and four seven-day post-MI hearts, based on the public [NCBI GEO Series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132880). It stores metadata and source links, not the source expression matrix. The sample-title numeric labels are recorded as source-derived subject labels; a domain reviewer should confirm the mapping before formal held-out-subject modelling. The retrieval fixture is a smoke benchmark, not an independently annotated relevance gold standard.

## Other CLI commands

```bash
cardiatlas resolve "MI"                        # -> canonical ontology concept
cardiatlas identifier GSE217494                 # -> gene symbol / accession / PMID resolution
cardiatlas ontology --category phenotype        # -> controlled cardiac concepts
cardiatlas harvest --domain myocardial_infarction --plan-only   # -> the bounded public acquisition plan
cardiatlas harvest --domain myocardial_infarction --output ./harvest   # -> live PubMed/GEO harvest, QC'd and deduplicated
cardiatlas promote-harvest ./harvest --output ./promoted        # -> promote a harvested artifact into candidate records
cardiatlas build-reference --version 1.0.0                      # -> build the checked-in reference Atlas
```

Network access is explicit; importing the package and running tests do not silently contact external services. `pubmed`/`geo`/`harvest`/`reconstruct-geo` are the only commands that do, all via `cardiatlas.ncbi.NcbiClient`, a small stdlib-only NCBI E-utilities/GEO client with built-in rate limiting.

## Inputs and outputs

**Inputs:** study/dataset/sample metadata, identifiers, phenotype and ontology terms, evidence records, JSONL records, relation bundles, and PubMed/GEO queries.

**Outputs:** typed metadata/evidence records, normalized identifiers and labels, SQLite/JSONL records, release manifests, hashes, snapshot diffs, and query results.

Unknown metadata remain unknown; normalization retains confidence and provenance rather than silently converting uncertain matches into facts.

## Validation

Automated checks cover schema integrity, identifiers, duplicate accessions, provenance, controlled relationship predicates, benchmark-readiness, release state, and metadata completeness (docs/release-checklist.md). Tests cover the public API and regression behavior, and CI checks that `schemas/*.json` hasn't drifted from `cardiatlas.models` (`scripts/generate_json_schemas.py --check`). Passing validation does not establish biological correctness; ontology mappings and scientific interpretation require review.

Reference bundles, schemas and validation fixtures live in the repository and source distribution; they are not embedded in the library wheel. Run `build-reference --root <repository-or-extracted-source-root>` against those files. A missing bundle fails explicitly.

## Limitations

Metadata quality is limited by the source records. Identifier and ontology normalization can remain ambiguous. Public-accession availability does not guarantee complete sample-level metadata or correct biological interpretation. CardiAtlas does not replace scientific review of study design or evidence.

A few internal modules (`snapshot.py`, `ingest.py`, `io.py`) predate, and functionally overlap with, `release.py`, `corpus_promote.py`/`promotion.py`, and `loader.py` respectively. They aren't part of the public `__init__.py` API surface and aren't used elsewhere in the codebase; they're left in place rather than restructured, since nothing currently depends on them and merging them isn't a functional fix so much as a cleanup with its own risk of regressions.

## License

GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later). See `LICENSE`.
