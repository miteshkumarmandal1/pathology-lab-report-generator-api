from typing import Any
from pydantic import BaseModel, Field, field_validator


ALLOWED_FIELD_TYPES = {"number", "text", "textarea", "boolean", "select"}


class TemplateUpsert(BaseModel):
    template_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{2,80}$")
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=80)
    description: str | None = None
    version: int = Field(default=1, ge=1)
    active: bool = True
    sections: list[dict[str, Any]] = Field(min_length=1)

    @field_validator("sections")
    @classmethod
    def validate_sections(cls, sections):
        if not sections:
            raise ValueError("At least one section is required")
        seen = set()
        for section in sections:
            if not isinstance(section, dict) or not section.get("title"):
                raise ValueError("Every section must be an object with a title")
            fields = section.get("fields", [])
            if not isinstance(fields, list):
                raise ValueError("Section fields must be a list")
            for item in fields:
                if not isinstance(item, dict):
                    raise ValueError("Each field must be an object")
                field_id = item.get("id")
                if not isinstance(field_id, str) or not field_id:
                    raise ValueError("Every field needs a non-empty id")
                if field_id in seen:
                    raise ValueError(f"Duplicate field id: {field_id}")
                seen.add(field_id)
                if item.get("type", "text") not in ALLOWED_FIELD_TYPES:
                    raise ValueError(f"Unsupported field type for {field_id}")
                if item.get("type") == "select" and not item.get("options"):
                    raise ValueError(f"Select field {field_id} needs options")
        return sections
