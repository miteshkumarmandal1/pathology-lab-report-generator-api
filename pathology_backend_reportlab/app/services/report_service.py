from datetime import datetime, timezone
from uuid import uuid4
from fastapi import HTTPException

from app.repositories.base import TemplateRepository, ReportRepository, SettingsRepository


class ReportService:
    def __init__(self, templates: TemplateRepository, reports: ReportRepository,
                 settings: SettingsRepository):
        self.templates = templates
        self.reports = reports
        self.settings = settings

    def _validate_results(self, template, results):
        fields = {}
        for section in template.get("sections", []):
            for field in section.get("fields", []):
                fields[field["id"]] = field

        unknown = set(results) - set(fields)
        if unknown:
            raise HTTPException(status_code=422, detail=f"Unknown result fields: {', '.join(sorted(unknown))}")

        for field_id, field in fields.items():
            value = results.get(field_id)
            if field.get("required") and (value is None or value == ""):
                raise HTTPException(status_code=422, detail=f"Missing required result: {field.get('label', field_id)}")
            if value is None or value == "":
                continue
            if field.get("type") == "number":
                try:
                    float(value)
                except (TypeError, ValueError):
                    raise HTTPException(status_code=422, detail=f"{field.get('label', field_id)} must be numeric")
            if field.get("type") == "boolean" and not isinstance(value, bool):
                raise HTTPException(status_code=422, detail=f"{field.get('label', field_id)} must be true or false")
            if field.get("type") == "select" and value not in field.get("options", []):
                raise HTTPException(status_code=422, detail=f"Invalid option for {field.get('label', field_id)}")

    def create_report(self, payload):
        template = self.templates.get(payload["template_id"])
        if not template or not template.get("active", True):
            raise HTTPException(status_code=404, detail="Active report template not found")

        self._validate_results(template, payload["results"])
        lab_settings = self.settings.get()
        now = datetime.now(timezone.utc).isoformat()
        report = {
            "report_id": str(uuid4()),
            "report_number": f"LAB-{datetime.now().strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}",
            "template_id": template["template_id"],
            "template_name": template["name"],
            "template_version": template.get("version", 1),
            "patient": payload["patient"],
            "results": payload["results"],
            "sample_type": payload.get("sample_type"),
            "collected_at": payload.get("collected_at").isoformat() if payload.get("collected_at") else None,
            "reported_at": now,
            "verified_by": payload.get("verified_by"),
            "remarks": payload.get("remarks"),
            "template_snapshot": template,
            "lab_settings_snapshot": lab_settings,
            "created_at": now,
        }
        return self.reports.save(report)

    def list_reports(self):
        return self.reports.list()

    def get_report(self, report_id):
        from uuid import UUID
        try:
            parsed_id = UUID(report_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid report ID")
        report = self.reports.get(parsed_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
