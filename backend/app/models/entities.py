from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="analyst")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(120), index=True)
    target_type: Mapped[str] = mapped_column(String(100))
    target_id: Mapped[str | None] = mapped_column(String(160), nullable=True)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)


@event.listens_for(AuditLog, "before_update")
def prevent_audit_update(_mapper: Any, _connection: Any, _target: AuditLog) -> None:
    raise ValueError("Audit records are append-only and cannot be updated")


@event.listens_for(AuditLog, "before_delete")
def prevent_audit_delete(_mapper: Any, _connection: Any, _target: AuditLog) -> None:
    raise ValueError("Audit records are append-only and cannot be deleted")


class NCRPComplaint(Base):
    __tablename__ = "ncrp_complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    complaint_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    source_file: Mapped[str | None] = mapped_column(String(500), nullable=True)
    crime_category: Mapped[str | None] = mapped_column(String(160), nullable=True)
    additional_info: Mapped[dict[str, Any] | str | None] = mapped_column(JSON, nullable=True)
    suspect_details: Mapped[dict[str, Any] | str | None] = mapped_column(JSON, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class CyberIndicator(Base):
    __tablename__ = "cyber_indicators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    complaint_id: Mapped[int | None] = mapped_column(ForeignKey("ncrp_complaints.id"), nullable=True, index=True)
    indicator_type: Mapped[str] = mapped_column(String(80), index=True)
    raw_value: Mapped[str] = mapped_column(Text)
    normalized_value: Mapped[str] = mapped_column(Text, index=True)
    extraction_method: Mapped[str] = mapped_column(String(30), default="regex")
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    status: Mapped[str] = mapped_column(String(40), default="New", index=True)


class Domain(Base):
    __tablename__ = "domains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_name: Mapped[str] = mapped_column(String(253), unique=True, index=True)
    registrar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    registration_details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    creation_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expiry_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    domain_status: Mapped[str | None] = mapped_column(String(120), nullable=True)
    abuse_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    legal_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    dns_records_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    nameservers_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    mx_records_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    resolved_ip: Mapped[str | None] = mapped_column(String(64), nullable=True)
    hosting_provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
    asn: Mapped[str | None] = mapped_column(String(80), nullable=True)
    cdn_proxy: Mapped[str | None] = mapped_column(String(120), nullable=True)
    ssl_info_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    historical_dns_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    last_checked: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BlacklistEntry(Base):
    __tablename__ = "blacklist_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_or_indicator: Mapped[str] = mapped_column(String(500), index=True)
    source_name: Mapped[str] = mapped_column(String(200))
    reason_category: Mapped[str | None] = mapped_column(String(160), nullable=True)
    reliability_confidence: Mapped[float] = mapped_column(Float, default=0.5)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    previous_action: Mapped[str | None] = mapped_column(String(255), nullable=True)
    related_domains_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="Unknown", index=True)


class WebsiteScan(Base):
    __tablename__ = "website_scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    indicator_id: Mapped[int | None] = mapped_column(ForeignKey("cyber_indicators.id"), nullable=True, index=True)
    domain_id: Mapped[int | None] = mapped_column(ForeignKey("domains.id"), nullable=True, index=True)
    input_url: Mapped[str] = mapped_column(Text)
    final_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    redirect_chain_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    visible_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    html_metadata_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    detected_elements_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    screenshot_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    screenshot_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    failure_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    scanned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class PaymentIntel(Base):
    __tablename__ = "payment_intel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("website_scans.id"), index=True)
    payment_modes_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    payment_gateway: Mapped[str | None] = mapped_column(String(255), nullable=True)
    gateway_domain: Mapped[str | None] = mapped_column(String(253), nullable=True)
    beneficiary_visible: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    upi_ids_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    qr_image_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    anonymous_payment_indicator: Mapped[bool] = mapped_column(Boolean, default=False)
    suspicious_payment_indicator: Mapped[bool] = mapped_column(Boolean, default=False)
    illegal_gateway_indicator: Mapped[str] = mapped_column(String(30), default="Requires Verification")
    payment_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    payment_risk_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_explanation: Mapped[str | None] = mapped_column(Text, nullable=True)


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_id: Mapped[int | None] = mapped_column(ForeignKey("domains.id"), nullable=True, index=True)
    scan_id: Mapped[int | None] = mapped_column(ForeignKey("website_scans.id"), nullable=True, index=True)
    domain_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    content_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    payment_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    intel_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    num_red_flags: Mapped[int] = mapped_column(Integer, default=0)
    num_applicable_criteria: Mapped[int] = mapped_column(Integer, default=0)
    weighted_risk_score: Mapped[float] = mapped_column(Float, default=0.0)
    red_flag_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(20), default="Low", index=True)
    ai_website_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    ai_fraud_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    ai_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_reasons_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    human_verification: Mapped[str] = mapped_column(String(40), default="Pending")
    verified_website_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    verified_fraud_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    verified_red_flags_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    reviewer_remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_recommended: Mapped[str] = mapped_column(String(40), default="Verify")
    verified_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class MonitoringSnapshot(Base):
    __tablename__ = "monitoring_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_id: Mapped[int] = mapped_column(ForeignKey("domains.id"), index=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    ip_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    dns_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    hosting_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    registrar_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    ssl_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    content_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    payment_gateway_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    payment_ids_state_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    related_domains_json: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    blacklist_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    availability_state_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class MonitoringAlert(Base):
    __tablename__ = "monitoring_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_id: Mapped[int] = mapped_column(ForeignKey("domains.id"), index=True)
    snapshot_id: Mapped[int | None] = mapped_column(ForeignKey("monitoring_snapshots.id"), nullable=True)
    alert_type: Mapped[str] = mapped_column(String(120), index=True)
    summary: Mapped[str] = mapped_column(Text)
    change_details_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    acknowledged_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Notice(Base):
    __tablename__ = "notices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    risk_assessment_id: Mapped[int] = mapped_column(ForeignKey("risk_assessments.id"), index=True)
    notice_type: Mapped[str] = mapped_column(String(80), default="Section 79(3)(b)")
    template_used: Mapped[str | None] = mapped_column(String(255), nullable=True)
    docx_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    pdf_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    file_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    generated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
