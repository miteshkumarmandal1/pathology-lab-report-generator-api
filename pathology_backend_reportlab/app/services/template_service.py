from datetime import datetime, timezone
from fastapi import HTTPException

from app.repositories.base import TemplateRepository


class TemplateService:
    def __init__(self, repository: TemplateRepository):
        self.repository = repository

    def list_templates(self, active_only=False):
        return self.repository.list(active_only)

    def get_template(self, template_id):
        item = self.repository.get(template_id)
        if not item:
            raise HTTPException(status_code=404, detail="Template not found")
        return item

    def save_template(self, data):
        existing = self.repository.get(data["template_id"])
        now = datetime.now(timezone.utc).isoformat()
        data["created_at"] = existing.get("created_at", now) if existing else now
        data["updated_at"] = now
        return self.repository.save(data)

    def delete_template(self, template_id):
        if not self.repository.delete(template_id):
            raise HTTPException(status_code=404, detail="Template not found")
