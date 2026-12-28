import pytest

from cardiatlas import DeliveryPlatformRecord
from cardiatlas.loader import record_from_dict
from cardiatlas.therapeutic_products import ProductMarketAccessRecord, TherapeuticProductRecord


def test_delivery_platform_is_independent_reusable_record():
    record = DeliveryPlatformRecord(
        id="delivery-1",
        name="Example myocardial delivery platform",
        platform_class="catheter_based",
        delivery_routes=["transendocardial_intramyocardial"],
        target_tissues=["myocardium"],
        imaging_guidance=["fusion imaging"],
        evidence_ids=["ev-1"],
        curation_status="company_reported",
    )
    restored = record_from_dict(record.to_dict())
    assert restored == record
    assert restored.record_type == "delivery_platform"


def test_delivery_platform_rejects_duplicate_evidence_ids():
    with pytest.raises(ValueError, match="evidence_ids must be unique"):
        DeliveryPlatformRecord(
            id="delivery-dup", name="Platform",
            evidence_ids=["ev-1", "ev-1"],
        )


def test_product_market_access_keeps_milestones_separate():
    market = ProductMarketAccessRecord(
        jurisdiction="JP",
        regulatory_status="submission_preparation",
        reimbursement_status="not_assessed",
        commercial_status="not_available",
        post_market_evidence_status="planned",
        authority="PMDA",
        evidence_ids=["ev-1"],
    )
    product = TherapeuticProductRecord(
        id="p-market", name="Example product", modality="autologous_cell",
        intended_indication="ischemic heart failure", evidence_ids=["ev-1"],
        market_access_records=[market],
        delivery_platform_ids=["delivery-1"],
    )
    restored = TherapeuticProductRecord.from_dict(product.to_dict())
    assert restored.market_access_records[0].regulatory_status == "submission_preparation"
    assert restored.market_access_records[0].reimbursement_status == "not_assessed"
    assert restored.market_access_records[0].commercial_status == "not_available"
    assert restored.delivery_platform_ids == ["delivery-1"]


def test_product_rejects_market_access_evidence_not_linked_to_product():
    with pytest.raises(ValueError, match="must be linked from the product"):
        TherapeuticProductRecord(
            id="p-market-invalid", name="Example product", modality="gene_therapy",
            intended_indication="ischemic heart failure",
            market_access_records=[
                ProductMarketAccessRecord(jurisdiction="JP", evidence_ids=["unlinked"])
            ],
        )


def test_company_update_bundle_does_not_fill_undisclosed_delivery_data():
    from pathlib import Path
    from cardiatlas.loader import read_bundle

    path = Path(__file__).resolve().parents[1] / "data" / "therapeutic_products" / "curated_evidence.v1.jsonl"
    records = read_bundle([path])
    delivery = next(x for x in records if x.record_type == "delivery_platform")
    assert delivery.curation_status == "company_reported"
    assert delivery.distribution_characterization["status"] == "not_reported"
    assert delivery.retention_characterization["status"] == "not_reported"
    assert "not_disclosed" == delivery.payload_compatibility[0]["payload_identity"]
