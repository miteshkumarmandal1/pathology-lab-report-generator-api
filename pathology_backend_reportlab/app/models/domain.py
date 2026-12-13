from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ReportTemplate(BaseModel):
    template_id: str
    name: str
    category: str
    description: str | None = None
    version: int = 1
    active: bool = True
    sections: list[dict[str, Any]]
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class LabSettings(BaseModel):
    lab_name: str = "ABC Diagnostic Centre"
    tagline: str = "Pathology & Diagnostic Laboratory"
    address: str = ""
    phone: str = ""
    email: str = ""
    registration_number: str = ""
    logo_data_uri: str | None = None
    footer_note: str = "Please correlate clinically. This report is subject to authorized verification."
    signatory_name: str = ""
    signatory_qualification: str = ""
    updated_at: datetime = Field(default_factory=utc_now)


class PatientDetails(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    age: str | None = Field(default=None, max_length=40)
    sex: str | None = Field(default=None, max_length=30)
    patient_id: str | None = Field(default=None, max_length=80)
    referring_doctor: str | None = Field(default=None, max_length=150)
    contact: str | None = Field(default=None, max_length=40)
    address: str | None = Field(default=None, max_length=300)


class ReportRecord(BaseModel):
    report_id: UUID = Field(default_factory=uuid4)
    report_number: str
    template_id: str
    template_name: str
    template_version: int
    patient: PatientDetails
    results: dict[str, Any]
    sample_type: str | None = None
    collected_at: datetime | None = None
    reported_at: datetime = Field(default_factory=utc_now)
    verified_by: str | None = None
    remarks: str | None = None
    template_snapshot: dict[str, Any]
    lab_settings_snapshot: dict[str, Any]
    created_at: datetime = Field(default_factory=utc_now)
