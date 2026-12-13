from pathlib import Path
import json

from app.repositories.memory import (
    InMemoryTemplateRepository, InMemoryReportRepository, InMemorySettingsRepository
)

ROOT = Path(__file__).resolve().parents[1]
SEED_DIR = ROOT / "seed_templates"


def load_seed_templates():
    templates = []
    for path in SEED_DIR.glob("*.json"):
        with path.open("r", encoding="utf-8") as handle:
            templates.append(json.load(handle))
    return templates


template_repository = InMemoryTemplateRepository(load_seed_templates())
report_repository = InMemoryReportRepository()
settings_repository = InMemorySettingsRepository({
    "lab_name": "ABC Diagnostic Centre",
    "tagline": "Pathology & Diagnostic Laboratory",
    "address": "Enter laboratory address",
    "phone": "",
    "email": "",
    "registration_number": "",
    "logo_data_uri": None,
    "footer_note": "Please correlate clinically. This report is subject to authorized verification.",
    "signatory_name": "",
    "signatory_qualification": "",
})
