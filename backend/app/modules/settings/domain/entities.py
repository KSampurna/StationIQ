from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class SettingEntry:
    key: str
    value: Any
    updated_at: datetime
