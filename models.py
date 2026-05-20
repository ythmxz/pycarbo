from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"


@dataclass
class Record:
    meal: str
    timing: str
    glucose: int
    carbs: Optional[int]
    insulin: int
    insulin_override: Optional[int]
    timestamp: datetime

    def display_meal(self) -> str:
        suffix = "*" if self.timing == "Depois" else ""
        return f"{self.meal}{suffix}"

    @property
    def date_str(self) -> str:
        return self.timestamp.strftime(DATE_FORMAT)

    @property
    def time_str(self) -> str:
        return self.timestamp.strftime(TIME_FORMAT)

    def to_row(self) -> Dict[str, str]:
        return {
            "date": self.date_str,
            "time": self.time_str,
            "meal": self.display_meal(),
            "glucose": str(self.glucose),
            "carbs": "" if self.carbs is None else str(self.carbs),
            "insulin": str(self.insulin),
            "insulin_override": ""
            if self.insulin_override is None
            else str(self.insulin_override),
        }

    @staticmethod
    def from_row(row: Dict[str, str]) -> "Record":
        timestamp = datetime.strptime(
            f"{row.get('date', '')} {row.get('time', '')}",
            f"{DATE_FORMAT} {TIME_FORMAT}",
        )
        meal_value = row.get("meal", "").strip()
        timing_value = row.get("timing", "").strip() or "Antes"
        if meal_value.endswith("*"):
            meal_value = meal_value[:-1]
            timing_value = "Depois"
        carbs = row.get("carbs")
        insulin_override = row.get("insulin_override")
        return Record(
            meal=meal_value,
            timing=timing_value,
            glucose=int(row.get("glucose", "0")),
            carbs=int(carbs) if carbs else None,
            insulin=int(row.get("insulin", "0")),
            insulin_override=int(insulin_override) if insulin_override else None,
            timestamp=timestamp,
        )
