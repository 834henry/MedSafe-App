"""Common contract for every MEDSAFE-NG AI engine (ADR-0005)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

from pydantic import BaseModel


class EngineMode(str, Enum):
    OFF = "off"
    SILENT = "silent"          # runs and logs, never shown to users
    ACTIVE = "active"
    RULES_ONLY = "rules_only"  # model disabled; deterministic rules only


class AiSuggestion(BaseModel):
    engine: str
    model_version: str
    inputs_hash: str
    output: dict[str, Any]
    confidence: float | None = None
    explanation: dict[str, Any] | None = None   # e.g. SHAP feature attributions


class Engine(ABC):
    name: str

    @abstractmethod
    def predict(self, payload: dict[str, Any], mode: EngineMode) -> list[AiSuggestion]:
        """Return suggestions. Callers decide whether to show them based on mode."""
