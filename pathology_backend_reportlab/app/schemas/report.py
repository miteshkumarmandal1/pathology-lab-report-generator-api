from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field

from app.models.domain import PatientDetails


class ReportCreate(BaseModel):
    template_id: str
    patient: PatientDetails
    results: dict[str, Any]
    sample_type: str | None = None
    collected_at: datetime | None = None
    verified_by: str | None = None
    remarks: str | None = None


class ReportSummary(BaseModel):
    report_id: str
    report_number: str
    template_id: str
    template_name: str
    patient_name: str
    reported_at: datetime
