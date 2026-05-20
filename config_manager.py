from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

DEFAULT_CONFIG = {
    "meals": ["Café", "Almoço", "Janta", "Lanche"],
    "default_meal_index": 3,
    "fixed_intervals": {
        "Café": [100, 130, 200],
        "Almoço": [100, 130, 250],
        "Janta": [130, 250],
        "Lanche": [100, 130, 200],
    },
    "fixed_values": {
        "Café": [0, 4, 6, 8],
        "Almoço": [0, 4, 6, 8],
        "Janta": [0, 4, 6],
        "Lanche": [0, 4, 6, 8],
    },
    "carb_ratios": {
        "Café": 15,
        "Almoço": 15,
        "Janta": 30,
        "Lanche": 15,
    },
    "sensitivity_factor": 45.0,
    "target_glucose": 130.0,
    "history_file": "historico.csv",
}


@dataclass
class Config:
    meals: List[str]
    default_meal_index: int
    fixed_intervals: Dict[str, List[int]]
    fixed_values: Dict[str, List[int]]
    carb_ratios: Dict[str, int]
    sensitivity_factor: float
    target_glucose: float
    history_file: str

    @staticmethod
    def from_dict(data: dict) -> "Config":
        merged = json.loads(json.dumps(DEFAULT_CONFIG))
        for key, value in data.items():
            if (
                isinstance(value, dict)
                and key in merged
                and isinstance(merged[key], dict)
            ):
                merged[key].update(value)
            else:
                merged[key] = value

        config = Config(
            meals=list(merged["meals"]),
            default_meal_index=int(merged.get("default_meal_index", 0)),
            fixed_intervals={k: list(v) for k, v in merged["fixed_intervals"].items()},
            fixed_values={k: list(v) for k, v in merged["fixed_values"].items()},
            carb_ratios={k: int(v) for k, v in merged["carb_ratios"].items()},
            sensitivity_factor=float(merged["sensitivity_factor"]),
            target_glucose=float(merged["target_glucose"]),
            history_file=str(merged["history_file"]),
        )
        config.ensure_meal_defaults()
        return config

    def ensure_meal_defaults(self) -> None:
        if not self.meals:
            self.meals = list(DEFAULT_CONFIG["meals"])

        if self.default_meal_index < 0 or self.default_meal_index >= len(self.meals):
            self.default_meal_index = min(3, len(self.meals) - 1)

        fallback_meal = self.meals[0]
        fallback_intervals = DEFAULT_CONFIG["fixed_intervals"].get(
            fallback_meal, [100, 130, 200]
        )
        fallback_values = DEFAULT_CONFIG["fixed_values"].get(
            fallback_meal, [0, 4, 6, 8]
        )
        fallback_ratio = DEFAULT_CONFIG["carb_ratios"].get(fallback_meal, 15)

        for meal in self.meals:
            if meal not in self.fixed_intervals:
                self.fixed_intervals[meal] = list(fallback_intervals)
            if meal not in self.fixed_values:
                self.fixed_values[meal] = list(fallback_values)
            if meal not in self.carb_ratios:
                self.carb_ratios[meal] = int(fallback_ratio)

            intervals = self.fixed_intervals.get(meal, [])
            values = list(self.fixed_values.get(meal, []))
            expected = len(intervals) + 1
            if len(values) < expected:
                filler = values[-1] if values else 0
                values.extend([filler] * (expected - len(values)))
            elif len(values) > expected:
                values = values[:expected]
            self.fixed_values[meal] = values

    def to_dict(self) -> dict:
        return {
            "meals": self.meals,
            "default_meal_index": self.default_meal_index,
            "fixed_intervals": self.fixed_intervals,
            "fixed_values": self.fixed_values,
            "carb_ratios": self.carb_ratios,
            "sensitivity_factor": self.sensitivity_factor,
            "target_glucose": self.target_glucose,
            "history_file": self.history_file,
        }


class ConfigManager:
    def __init__(self, path: str = "config.json") -> None:
        self.path = Path(path)

    def load(self) -> Config:
        if not self.path.exists():
            config = Config.from_dict(DEFAULT_CONFIG)
            self.save(config)
            return config

        with self.path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return Config.from_dict(data)

    def save(self, config: Config) -> None:
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(config.to_dict(), handle, ensure_ascii=False, indent=2)
