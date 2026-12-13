from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from io import BytesIO

from app.core.dependencies import template_repository, report_repository, settings_repository
from app.schemas.template import TemplateUpsert
from app.schemas.report import ReportCreate
from app.schemas.settings import LabSettingsUpdate
from app.services.template_service import TemplateService
from app.services.report_service import ReportService
from app.services.pdf_service import render_report_pdf

api_router = APIRouter()


def get_template_service():
    return TemplateService(template_repository)


def get_report_service():
    return ReportService(template_repository, report_repository, settings_repository)


@api_router.get("/health")
def health():
    return {"status": "ok"}


@api_router.get("/templates")
def list_templates(active_only: bool = False, service: TemplateService = Depends(get_template_service)):
    return service.list_templates(active_only)


@api_router.get("/templates/{template_id}")
def get_template(template_id: str, service: TemplateService = Depends(get_template_service)):
    return service.get_template(template_id)


@api_router.post("/templates", status_code=201)
def create_template(payload: TemplateUpsert, service: TemplateService = Depends(get_template_service)):
    if service.repository.get(payload.template_id):
        raise HTTPException(status_code=409, detail="Template ID already exists")
    return service.save_template(payload.model_dump())


@api_router.put("/templates/{template_id}")
def update_template(template_id: str, payload: TemplateUpsert,
                    service: TemplateService = Depends(get_template_service)):
    if template_id != payload.template_id:
        raise HTTPException(status_code=400, detail="Path template_id must match payload template_id")
    service.get_template(template_id)
    return service.save_template(payload.model_dump())


@api_router.delete("/templates/{template_id}", status_code=204)
def delete_template(template_id: str, service: TemplateService = Depends(get_template_service)):
    service.delete_template(template_id)
    return Response(status_code=204)


@api_router.get("/reports")
def list_reports(service: ReportService = Depends(get_report_service)):
    return service.list_reports()


@api_router.post("/reports", status_code=201)
def create_report(payload: ReportCreate, service: ReportService = Depends(get_report_service)):
    return service.create_report(payload.model_dump())


@api_router.get("/reports/{report_id}")
def get_report(report_id: str, service: ReportService = Depends(get_report_service)):
    return service.get_report(report_id)


@api_router.get("/reports/{report_id}/pdf")
def get_report_pdf(report_id: str, service: ReportService = Depends(get_report_service)):
    report = service.get_report(report_id)
    pdf_bytes = render_report_pdf(report)
    filename = f"{report['report_number']}.pdf"
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{filename}"'}
    )


@api_router.get("/settings")
def get_settings():
    return settings_repository.get()


@api_router.put("/settings")
def update_settings(payload: LabSettingsUpdate):
    return settings_repository.save(payload.model_dump())
