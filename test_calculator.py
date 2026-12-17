"""Unit tests for Neapolitan Pizza Dough Engine (Caputo Nuvola)."""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pizza_calculator.model import (
    PizzaCalculationInput,
    calculate_fresh_yeast_pct,
    calculate_pizza_recipe,
    calculate_water_temperature,
)


class TestPizzaCalculatorModel(unittest.TestCase):
    """Test suite for mathematical and culinary accuracy."""

    def test_bakers_percentages_mass_conservation(self) -> None:
        """Flour + Water + Yeast + Salt must strictly equal total dough weight."""
        inp = PizzaCalculationInput(
            ball_count=6,
            ball_weight_g=270.0,
            rt_hours=4.0,
            ct_hours=20.0,
            hydration_pct=70.0,
            salt_pct=2.8,
            oil_pct=0.0,
        )
        res = calculate_pizza_recipe(inp)

        expected_total = 6 * 270.0
        self.assertAlmostEqual(res.total_dough_weight_g, expected_total, delta=0.5)

        calculated_sum = (
            res.flour_g + res.water_g + res.fresh_yeast_g + res.salt_g + res.oil_g
        )
        self.assertAlmostEqual(calculated_sum, expected_total, delta=1.0)
        self.assertAlmostEqual(res.water_g / res.flour_g, 0.70, delta=0.005)
        self.assertAlmostEqual(res.salt_g / res.flour_g, 0.028, delta=0.002)

    def test_craig_yeast_curve_baseline(self) -> None:
        """8 hours at 20°C with no cold fermentation should require approx 2.0-2.3g yeast per kg flour."""
        yeast_pct, _ = calculate_fresh_yeast_pct(
            rt_hours=8.0,
            ct_hours=0.0,
            rt_temp_c=20.0,
            hydration_fraction=0.70,
            salt_fraction=0.028,
        )
        # yeast_pct is % of flour (e.g. 0.21% means 2.1g per 1000g flour)
        yeast_g_per_kg = yeast_pct * 10.0
        self.assertGreater(yeast_g_per_kg, 1.8)
        self.assertLess(yeast_g_per_kg, 2.4)

    def test_cold_fermentation_retardation(self) -> None:
        """Adding 20h in the fridge (4°C) should require less yeast than a fast 4h room-temp rise."""
        fast_pct, _ = calculate_fresh_yeast_pct(
            rt_hours=4.0,
            ct_hours=0.0,
            rt_temp_c=21.0,
        )
        cold_pct, _ = calculate_fresh_yeast_pct(
            rt_hours=4.0,
            ct_hours=20.0,
            rt_temp_c=21.0,
            ct_temp_c=4.0,
        )
        # Cold hours slow down fermentation, but overall cycle has more time to develop,
        # so cold_pct should be lower than a fast 4h-only rise
        self.assertLess(cold_pct, fast_pct)

    def test_temperature_scaling(self) -> None:
        """Warmer room temp requires less yeast."""
        yeast_18c, _ = calculate_fresh_yeast_pct(
            rt_hours=8.0, ct_hours=0.0, rt_temp_c=18.0
        )
        yeast_25c, _ = calculate_fresh_yeast_pct(
            rt_hours=8.0, ct_hours=0.0, rt_temp_c=25.0
        )
        self.assertGreater(yeast_18c, yeast_25c)

    def test_water_temperature_calculation(self) -> None:
        """Stand mixer friction (7.5°C) at 22°C room temp should require cold water."""
        temp = calculate_water_temperature(rt_temp_c=22.0, knead_method="stand_mixer")
        # (3 * 23.5) - (22 + 22 + 7.5) = 70.5 - 51.5 = 19.0°C
        self.assertAlmostEqual(temp, 19.0, delta=0.5)

        # In a hot room (26°C): (3 * 23.5) - (26 + 26 + 7.5) = 70.5 - 59.5 = 11.0°C
        temp_hot = calculate_water_temperature(
            rt_temp_c=26.0, knead_method="stand_mixer"
        )
        self.assertAlmostEqual(temp_hot, 11.0, delta=0.5)

    def test_schedule_generation(self) -> None:
        """Schedule should contain all milestones and end at target bake time."""
        target = datetime(2026, 11, 15, 19, 0, 0)
        inp = PizzaCalculationInput(
            ball_count=4,
            ball_weight_g=270.0,
            rt_hours=4.0,
            ct_hours=20.0,
            target_bake_time=target,
        )
        res = calculate_pizza_recipe(inp)
        self.assertTrue(len(res.schedule) >= 8)
        self.assertEqual(res.schedule[-1].timestamp, target)

    def test_schedule_respects_short_rt(self) -> None:
        """Room-temperature stages must not exceed the RT time the user entered."""
        target = datetime(2026, 11, 15, 19, 0, 0)
        for rt, ct in [(1.0, 20.0), (0.5, 0.0), (2.0, 0.0), (4.0, 20.0), (8.0, 0.0)]:
            inp = PizzaCalculationInput(
                rt_hours=rt, ct_hours=ct, target_bake_time=target
            )
            sched = calculate_pizza_recipe(inp).schedule
            puntata = next(s for s in sched if s.stage_type == "rest" and "Puntata" in s.title)
            # puntata start -> bake time = RT hours + CT hours
            elapsed_h = (target - puntata.timestamp).total_seconds() / 3600
            self.assertAlmostEqual(elapsed_h, rt + ct, delta=0.01, msg=f"RT={rt} CT={ct}")
            stamps = [s.timestamp for s in sched]
            self.assertEqual(stamps, sorted(stamps))

    def test_cold_schedule_balls_before_fridge(self) -> None:
        """With cold maturation, staglio happens before the fridge and balls get 3-4 h appretto."""
        target = datetime(2026, 11, 15, 19, 0, 0)
        for rt in (4.0, 5.0, 6.0, 8.0):
            inp = PizzaCalculationInput(rt_hours=rt, ct_hours=20.0, target_bake_time=target)
            sched = calculate_pizza_recipe(inp).schedule
            types = [s.stage_type for s in sched]
            self.assertLess(types.index("staglio"), types.index("cold"), msg=f"RT={rt}")
            self.assertEqual(types.count("staglio"), 1)
            cold = sched[types.index("cold")]
            appretto_start = sched[types.index("cold") + 1].timestamp
            self.assertAlmostEqual(
                (appretto_start - cold.timestamp).total_seconds() / 3600, 20.0, delta=0.01
            )
            appretto_h = (target - appretto_start).total_seconds() / 3600
            self.assertGreaterEqual(appretto_h, 3.0, msg=f"RT={rt}")
            self.assertLessEqual(appretto_h, 4.0, msg=f"RT={rt}")


if __name__ == "__main__":
    unittest.main()
