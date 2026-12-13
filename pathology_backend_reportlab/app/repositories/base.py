from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID


class TemplateRepository(ABC):
    @abstractmethod
    def list(self, active_only: bool = False) -> list[dict[str, Any]]: ...
    @abstractmethod
    def get(self, template_id: str) -> dict[str, Any] | None: ...
    @abstractmethod
    def save(self, template: dict[str, Any]) -> dict[str, Any]: ...
    @abstractmethod
    def delete(self, template_id: str) -> bool: ...


class ReportRepository(ABC):
    @abstractmethod
    def list(self) -> list[dict[str, Any]]: ...
    @abstractmethod
    def get(self, report_id: UUID) -> dict[str, Any] | None: ...
    @abstractmethod
    def save(self, report: dict[str, Any]) -> dict[str, Any]: ...


class SettingsRepository(ABC):
    @abstractmethod
    def get(self) -> dict[str, Any]: ...
    @abstractmethod
    def save(self, value: dict[str, Any]) -> dict[str, Any]: ...
