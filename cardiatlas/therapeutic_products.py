"""Structured evidence records for regenerative and genetic therapeutic products.

These records describe product identity, manufacturing, potency, quality, stability,
regulatory state and linked evidence. They are research metadata, not a release
decision, regulatory determination, or proof of clinical efficacy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any, Literal

from .models import AtlasRecord

ProductModality = Literal[
    "autologous_cell", "allogeneic_cell", "engineered_tissue", "gene_therapy",
    "gene_editing", "cell_gene_combination", "secretome", "other",
]
EvidenceStatus = Literal["not_reported", "reported", "source_verified", "expert_reviewed"]
RegulatoryStatus = Literal[
    "preclinical", "clinical_trial", "scientific_advice", "classification",
    "application_submitted", "authorized", "withdrawn", "unknown",
]
MarketRegulatoryStatus = Literal[
    "not_started", "regulatory_consultation", "submission_preparation",
    "application_submitted", "under_review", "authorized", "rejected",
    "withdrawn", "unknown",
]
ReimbursementStatus = Literal[
    "not_assessed", "evidence_preparation", "application_submitted",
    "under_review", "reimbursed", "not_reimbursed", "unknown",
]
CommercialStatus = Literal[
    "not_available", "planned", "launched", "suspended", "discontinued", "unknown",
]
PostMarketEvidenceStatus = Literal[
    "not_planned", "planned", "study_in_preparation", "enrolling", "ongoing",
    "completed", "not_reported", "unknown",
]


@dataclass(frozen=True, slots=True)
class PotencyAssay:
    """A functional assay with explicit assay context and evidence provenance."""
    assay_name: str
    biological_function: str
    method: str
    result: str | None = None
    units: str | None = None
    acceptance_criterion: str | None = None
    evidence_ids: list[str] = field(default_factory=list)
    status: EvidenceStatus = "not_reported"

    def __post_init__(self) -> None:
        if not all(x.strip() for x in (self.assay_name, self.biological_function, self.method)):
            raise ValueError("potency assay requires name, biological function and method")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("potency assay evidence_ids must be unique")


@dataclass(frozen=True, slots=True)
class ManufacturingProfile:
    source_material: str | None = None
    autologous_or_allogeneic: Literal["autologous", "allogeneic", "not_applicable", "unknown"] = "unknown"
    expansion_or_processing: str | None = None
    purification: str | None = None
    delivery_route: str | None = None
    manufacturing_standard: str | None = None
    batch_count_reported: int | None = None
    batch_variability: str | None = None
    process_parameters: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.batch_count_reported is not None and self.batch_count_reported < 0:
            raise ValueError("batch_count_reported cannot be negative")


@dataclass(frozen=True, slots=True)
class ProductRegulatoryRecord:
    jurisdiction: str
    status: RegulatoryStatus
    authority: str | None = None
    procedure_or_trial_id: str | None = None
    as_of_date: str | None = None
    scope_note: str = ""
    evidence_ids: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.jurisdiction.strip():
            raise ValueError("regulatory record requires a jurisdiction")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("regulatory evidence_ids must be unique")



@dataclass(frozen=True, slots=True)
class ProductMarketAccessRecord:
    """Jurisdiction-specific commercialization milestones, not clinical efficacy."""
    jurisdiction: str
    regulatory_status: MarketRegulatoryStatus = "unknown"
    reimbursement_status: ReimbursementStatus = "unknown"
    commercial_status: CommercialStatus = "unknown"
    post_market_evidence_status: PostMarketEvidenceStatus = "unknown"
    authority: str | None = None
    as_of_date: str | None = None
    evidence_ids: list[str] = field(default_factory=list)
    scope_note: str = ""

    def __post_init__(self) -> None:
        if not self.jurisdiction.strip():
            raise ValueError("market access record requires a jurisdiction")
        if self.regulatory_status not in MarketRegulatoryStatus.__args__:
            raise ValueError(f"unsupported market regulatory status: {self.regulatory_status!r}")
        if self.reimbursement_status not in ReimbursementStatus.__args__:
            raise ValueError(f"unsupported reimbursement status: {self.reimbursement_status!r}")
        if self.commercial_status not in CommercialStatus.__args__:
            raise ValueError(f"unsupported commercial status: {self.commercial_status!r}")
        if self.post_market_evidence_status not in PostMarketEvidenceStatus.__args__:
            raise ValueError(f"unsupported post-market evidence status: {self.post_market_evidence_status!r}")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("market access evidence_ids must be unique")


@dataclass(slots=True)
class TherapeuticProductRecord(AtlasRecord):
    """Versionable first-class Atlas record; efficacy claims remain evidence-linked."""
    record_type: str = field(default="therapeutic_product", init=False)
    modality: ProductModality = "other"
    intended_indication: str = ""
    product_identity: dict[str, Any] = field(default_factory=dict)
    genetic_target: str | None = None
    delivery_vector_or_construct: str | None = None
    cell_source_and_phenotype: str | None = None
    manufacturing: ManufacturingProfile = field(default_factory=ManufacturingProfile)
    quality_attributes: dict[str, Any] = field(default_factory=dict)
    potency_assays: list[PotencyAssay] = field(default_factory=list)
    release_criteria: dict[str, Any] = field(default_factory=dict)
    stability: dict[str, Any] = field(default_factory=dict)
    regulatory_records: list[ProductRegulatoryRecord] = field(default_factory=list)
    market_access_records: list[ProductMarketAccessRecord] = field(default_factory=list)
    delivery_platform_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    version: int = 1
    supersedes: str | None = None
    limitations: list[str] = field(default_factory=list)
    product_schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.name.strip() or not self.intended_indication.strip():
            raise ValueError("product id, name and intended_indication are required")
        if self.version < 1:
            raise ValueError("product version must be positive")
        if self.product_schema_version != "1.0":
            raise ValueError("unsupported therapeutic product schema version")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("product evidence_ids must be unique")
        if len(set(self.delivery_platform_ids)) != len(self.delivery_platform_ids):
            raise ValueError("product delivery_platform_ids must be unique")
        if len({(r.jurisdiction, r.authority) for r in self.market_access_records}) != len(self.market_access_records):
            raise ValueError("duplicate market access record for the same jurisdiction and authority")
        for market in self.market_access_records:
            if not set(market.evidence_ids) <= set(self.evidence_ids):
                raise ValueError("market access evidence_ids must be linked from the product")
        if len({(r.jurisdiction, r.authority, r.procedure_or_trial_id) for r in self.regulatory_records}) != len(self.regulatory_records):
            raise ValueError("duplicate regulatory record for the same procedure")

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["evidence_ids"] = list(self.evidence_ids)
        payload["potency_assays"] = [asdict(x) for x in self.potency_assays]
        payload["regulatory_records"] = [asdict(x) for x in self.regulatory_records]
        payload["market_access_records"] = [asdict(x) for x in self.market_access_records]
        payload["limitations"] = list(self.limitations)
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "TherapeuticProductRecord":
        """Reconstruct nested typed records from a JSON bundle payload."""
        raw = dict(payload)
        raw.pop("record_type", None)
        raw["manufacturing"] = ManufacturingProfile(**raw.get("manufacturing", {}))
        raw["potency_assays"] = [
            item if isinstance(item, PotencyAssay) else PotencyAssay(**item)
            for item in raw.get("potency_assays", [])
        ]
        raw["regulatory_records"] = [
            item if isinstance(item, ProductRegulatoryRecord) else ProductRegulatoryRecord(**item)
            for item in raw.get("regulatory_records", [])
        ]
        raw["market_access_records"] = [
            item if isinstance(item, ProductMarketAccessRecord) else ProductMarketAccessRecord(**item)
            for item in raw.get("market_access_records", [])
        ]
        allowed = {item.name for item in fields(cls) if item.init}
        unknown = set(raw) - allowed
        if unknown:
            raise ValueError(f"unknown therapeutic product fields: {sorted(unknown)}")
        return cls(**raw)
