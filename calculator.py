from __future__ import annotations

from typing import Optional

from config_manager import Config


class InsulinCalculator:
    def __init__(self, config: Config) -> None:
        self.config = config

    def calculate_fixed(self, meal: str, glucose: int) -> int:
        thresholds = self.config.fixed_intervals.get(meal, [])
        values = self.config.fixed_values.get(meal, [])
        if not thresholds or len(values) != len(thresholds) + 1:
            return 0

        if glucose < thresholds[0]:
            return values[0]

        for index in range(1, len(thresholds)):
            if glucose <= thresholds[index]:
                return values[index]

        return values[-1]

    def calculate_carb(self, meal: str, glucose: int, carbs: int) -> int:
        ratio = self.config.carb_ratios.get(meal, 1)
        if ratio <= 0:
            ratio = 1

        insulin_for_carbs = carbs / ratio
        correction = (
            glucose - self.config.target_glucose
        ) / self.config.sensitivity_factor
        total = insulin_for_carbs + correction

        if total < 0:
            return 0

        return int(total + 0.5)

    def calculate(
        self,
        meal: str,
        glucose: int,
        carbs: Optional[int],
        insulin_override: Optional[int],
    ) -> int:
        if insulin_override is not None:
            return insulin_override

        if carbs is None:
            return self.calculate_fixed(meal, glucose)

        return self.calculate_carb(meal, glucose, carbs)
