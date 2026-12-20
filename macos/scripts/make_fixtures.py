"""Generate Tests/PizzaCoreTests/fixtures.json from the Python model (../model.py).

Usage (from macos/): python3 scripts/make_fixtures.py
Re-run after changing model.py; the Swift tests then check that Model.swift
gives the same numbers, texts and timings.
"""

import json
import random
import sys
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from model import PizzaCalculationInput, calculate_pizza_recipe  # noqa: E402

TARGET = datetime(2026, 11, 15, 19, 0, 0)
rng = random.Random(42)

cases = [PizzaCalculationInput(target_bake_time=TARGET)]
for rt, ct in [(1.0, 20.0), (0.5, 0.0), (2.0, 0.0), (4.0, 20.0), (8.0, 0.0), (4.0, 44.0), (24.0, 60.0)]:
    cases.append(PizzaCalculationInput(rt_hours=rt, ct_hours=ct, target_bake_time=TARGET))
for _ in range(300):
    cases.append(
        PizzaCalculationInput(
            ball_count=rng.randint(1, 40),
            ball_weight_g=float(rng.randint(180, 360)),
            rt_hours=rng.randint(1, 96) * 0.5,
            ct_hours=float(rng.choice([0, 0, rng.randint(1, 96)])),
            rt_temp_c=rng.randint(30, 64) * 0.5,
            ct_temp_c=rng.randint(4, 16) * 0.5,
            hydration_pct=rng.randint(116, 160) * 0.5,
            salt_pct=round(rng.randint(18, 35) * 0.1, 1),
            oil_pct=rng.choice([0.0, 0.0, rng.randint(1, 6) * 0.5]),
            knead_method=rng.choice(["hand", "spiral", "stand_mixer", "food_processor"]),
            target_bake_time=TARGET,
        )
    )

out = []
for c in cases:
    r = calculate_pizza_recipe(c)
    out.append(
        {
            "input": {
                "ballCount": c.ball_count, "ballWeightG": c.ball_weight_g,
                "rtHours": c.rt_hours, "ctHours": c.ct_hours,
                "rtTempC": c.rt_temp_c, "ctTempC": c.ct_temp_c,
                "hydrationPct": c.hydration_pct, "saltPct": c.salt_pct,
                "oilPct": c.oil_pct, "kneadMethod": c.knead_method,
            },
            "result": {
                "totalDoughWeightG": r.total_dough_weight_g, "flourG": r.flour_g, "waterG": r.water_g,
                "freshYeastG": r.fresh_yeast_g, "saltG": r.salt_g, "oilG": r.oil_g,
                "freshYeastPct": r.fresh_yeast_pct, "effectiveRTHours": r.effective_rt_hours,
                "recommendedWaterTempC": r.recommended_water_temp_c,
                "warnings": r.warnings, "proTips": r.pro_tips,
                "schedule": [
                    {
                        "secondsBeforeBake": (TARGET - s.timestamp).total_seconds(),
                        "title": s.title, "description": s.description, "stage": s.stage_type,
                    }
                    for s in r.schedule
                ],
            },
        }
    )

dest = Path(__file__).resolve().parent.parent / "Tests" / "PizzaCoreTests" / "fixtures.json"
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(f"{len(out)} cases -> {dest}")
