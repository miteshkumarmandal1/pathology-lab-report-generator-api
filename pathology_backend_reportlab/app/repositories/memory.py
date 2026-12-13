from copy import deepcopy
from threading import RLock
from uuid import UUID

from app.repositories.base import TemplateRepository, ReportRepository, SettingsRepository


class InMemoryTemplateRepository(TemplateRepository):
    def __init__(self, initial=None):
        self._items = {x["template_id"]: deepcopy(x) for x in (initial or [])}
        self._lock = RLock()

    def list(self, active_only=False):
        with self._lock:
            values = deepcopy(list(self._items.values()))
        return [x for x in values if x.get("active", True)] if active_only else values

    def get(self, template_id):
        with self._lock:
            item = self._items.get(template_id)
            return deepcopy(item) if item else None

    def save(self, template):
        with self._lock:
            self._items[template["template_id"]] = deepcopy(template)
            return deepcopy(template)

    def delete(self, template_id):
        with self._lock:
            return self._items.pop(template_id, None) is not None


class InMemoryReportRepository(ReportRepository):
    def __init__(self):
        self._items = {}
        self._lock = RLock()

    def list(self):
        with self._lock:
            return deepcopy(sorted(self._items.values(), key=lambda x: x["reported_at"], reverse=True))

    def get(self, report_id: UUID):
        with self._lock:
            item = self._items.get(str(report_id))
            return deepcopy(item) if item else None

    def save(self, report):
        with self._lock:
            self._items[str(report["report_id"])] = deepcopy(report)
            return deepcopy(report)


class InMemorySettingsRepository(SettingsRepository):
    def __init__(self, initial):
        self._value = deepcopy(initial)
        self._lock = RLock()

    def get(self):
        with self._lock:
            return deepcopy(self._value)

    def save(self, value):
        with self._lock:
            self._value = deepcopy(value)
            return deepcopy(value)
