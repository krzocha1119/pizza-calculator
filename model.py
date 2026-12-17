"""Neapolitan Pizza Dough Calculation Engine.

Specifically calibrated for Caputo Nuvola flour (W 270-290, P/L 0.50-0.60)
and Fresh Yeast (Lievito di Birra Fresco) following TXCraig1 prediction models
and contemporary Neapolitan pizza standards (Pizza Contemporanea / Canotto).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import math


@dataclass
class PizzaCalculationInput:
    """User inputs for pizza dough calculation."""

    ball_count: int = 4
    ball_weight_g: float = 270.0
    rt_hours: float = 4.0
    ct_hours: float = 20.0
    rt_temp_c: float = 21.0
    ct_temp_c: float = 4.0
    hydration_pct: float = 70.0  # e.g. 70.0 for 70%
    salt_pct: float = 2.8  # e.g. 2.8 for 2.8% of flour
    oil_pct: float = 0.0  # 0.0% authentic AVPN; 1.0-2.0% for home ovens < 350C
    knead_method: str = "stand_mixer"  # hand, stand_mixer, spiral, food_processor
    target_bake_time: datetime | None = None


@dataclass
class ScheduleStep:
    """A scheduled milestone in dough preparation."""

    timestamp: datetime
    title: str
    description: str
    stage_type: str  # prep, knead, rest, cold, staglio, bake


@dataclass
class PizzaCalculationResult:
    """Calculated ingredients, process parameters, and culinary guidance."""

    total_dough_weight_g: float
    flour_g: float
    water_g: float
    fresh_yeast_g: float
    salt_g: float
    oil_g: float

    # Parameters
    hydration_pct: float
    salt_pct: float
    oil_pct: float
    fresh_yeast_pct: float
    effective_rt_hours: float
    recommended_water_temp_c: float

    # Advisory messages
    warnings: list[str] = field(default_factory=list)
    pro_tips: list[str] = field(default_factory=list)
    schedule: list[ScheduleStep] = field(default_factory=list)


# Kneading friction factors (temperature rise during kneading in °C)
KNEAD_FRICTION_MAP: dict[str, float] = {
    "hand": 1.5,
    "spiral": 4.0,
    "stand_mixer": 7.5,
    "food_processor": 12.0,
}

KNEAD_METHOD_LABELS: dict[str, str] = {
    "hand": "Ręcznie (Hand kneading)",
    "spiral": "Mieszałka spiralna (Spiral mixer)",
    "stand_mixer": "Mikser planetarny (Stand mixer)",
    "food_processor": "Robot kuchenny / Malakser",
}


def calculate_fresh_yeast_pct(
    rt_hours: float,
    ct_hours: float,
    rt_temp_c: float = 21.0,
    ct_temp_c: float = 4.0,
    hydration_fraction: float = 0.70,
    salt_fraction: float = 0.028,
) -> tuple[float, float]:
    """Calculate the fresh yeast baker's percentage relative to flour weight.

    Utilizes the TXCraig1 empirical fermentation rate curve with Arrhenius-based
    biological temperature scaling and cold dormancy correction factor for fresh
    compressed yeast (Lievito di birra fresco).

    Returns:
        tuple[yeast_percentage, effective_rt_hours]
    """
    # Biological metabolic rate relative to 20°C: r(T) = exp(0.122 * (T - 20))
    # At 4°C, yeast enters a semi-dormant state with cell membrane stiffening;
    # enzymatic activity remains active (~35%), but gas generation slows to ~8-10%.
    r_rt = math.exp(0.122 * (rt_temp_c - 20.0))
    dormancy_factor = 0.65 if ct_temp_c <= 5.0 else 0.85
    r_ct = math.exp(0.122 * (ct_temp_c - 20.0)) * dormancy_factor

    # Convert cold hours to equivalent hours at the given room temperature
    relative_ct_rate = max(0.01, r_ct / max(0.1, r_rt))
    effective_rt_hours = rt_hours + (relative_ct_rate * ct_hours)
    effective_rt_hours = max(0.5, effective_rt_hours)

    # Base Craig's power law fit for Fresh Yeast at 20°C: Y% = 2.5523 * (h ** -1.198)
    base_yeast_pct_at_20c = 2.5523 * (effective_rt_hours**-1.198)

    # Scale to current room temperature
    temp_factor = math.exp(-0.122 * (rt_temp_c - 20.0))
    yeast_pct = base_yeast_pct_at_20c * temp_factor

    # Adjust for salt inhibition and hydration mobility
    salt_factor = 1.0 + 0.15 * ((salt_fraction - 0.028) / 0.01)
    hydration_factor = 1.0 - 0.35 * (hydration_fraction - 0.70)
    yeast_pct = yeast_pct * salt_factor * hydration_factor

    # Bounds safety check (minimum 0.015% = 0.15g/kg, maximum 1.2% = 12g/kg)
    yeast_pct = max(0.015, min(1.20, yeast_pct))
    return yeast_pct, effective_rt_hours


def calculate_water_temperature(
    rt_temp_c: float,
    knead_method: str = "stand_mixer",
    target_dough_temp_c: float = 23.5,
) -> float:
    """Calculate optimal water temperature according to the Neapolitan temperature balance rule.

    Formula: T_water = (3 * T_target_dough) - (T_room + T_flour + T_friction)
    Assuming flour temperature matches room temperature.
    """
    friction = KNEAD_FRICTION_MAP.get(knead_method, 7.0)
    flour_temp = rt_temp_c
    water_temp = (3.0 * target_dough_temp_c) - (rt_temp_c + flour_temp + friction)
    return round(water_temp, 1)


def generate_schedule(
    inputs: PizzaCalculationInput,
    base_time: datetime | None = None,
) -> list[ScheduleStep]:
    """Generate a step-by-step restaurant-grade schedule leading up to baking."""
    if base_time is None:
        # Default target bake time: today or tomorrow at 19:00
        now = datetime.now()
        target = now.replace(hour=19, minute=0, second=0, microsecond=0)
        total_time_needed = timedelta(hours=inputs.rt_hours + inputs.ct_hours + 1.0)
        if target - total_time_needed < now:
            target += timedelta(days=1)
        base_time = target

    total_rt = inputs.rt_hours
    ct = inputs.ct_hours

    # Room-temperature (RT) time is split into puntata (bulk rise, starts right
    # after kneading and includes the strengthening folds) and appretto (final
    # rise of the balls right before baking).
    #
    # With cold maturation the dough is balled BEFORE it goes into the fridge
    # (staglio -> balls in the fridge -> balls warm up and rise 3-4 h). Dividing a
    # cold 4 °C block straight out of the fridge is hard on the gluten, and freshly
    # formed balls would then need 5-6 h to relax, which the RT budget rarely allows.
    if ct > 0:
        # 3-4 h appretto after the fridge, the rest of RT for the puntata.
        appretto_hours = min(4.0, max(3.0, total_rt - 2.0))
        puntata_rt_hours = total_rt - appretto_hours
        if puntata_rt_hours < 0.75:
            # Very short RT: split proportionally (a warning is shown elsewhere).
            puntata_rt_hours = total_rt * 0.25
            appretto_hours = total_rt - puntata_rt_hours
    else:
        # Pure RT fermentation (AVPN style): bulk rise, staglio, appretto in boxes.
        appretto_hours = max(2.0, total_rt * 0.6)
        puntata_rt_hours = max(1.0, total_rt - appretto_hours)
        # The minimums above must never stretch the plan beyond the RT time the
        # user entered (the yeast amount is calculated for exactly that RT).
        if appretto_hours + puntata_rt_hours > total_rt:
            appretto_hours = total_rt * 0.6
            puntata_rt_hours = total_rt - appretto_hours

    # Strengthening folds happen at the start of the puntata: short sets
    # (about a minute each) every 15 min, with the dough resting covered in between.
    fold_window_min = min(30.0, puntata_rt_hours * 60.0 * 0.5)
    fold_count = min(3, 1 + int(fold_window_min // 15))
    last_fold_offset_h = (fold_count - 1) * 0.25
    # Staglio is done in the last ~15-20 min of the puntata.
    staglio_hours = min(1.0 / 3.0, (puntata_rt_hours - last_fold_offset_h) * 0.5)

    bake_time = base_time
    appretto_start = bake_time - timedelta(hours=appretto_hours)
    fridge_in_time = appretto_start - timedelta(hours=ct)
    puntata_end = fridge_in_time  # == appretto_start when ct == 0
    puntata_start_time = puntata_end - timedelta(hours=puntata_rt_hours)
    staglio_time = puntata_end - timedelta(hours=staglio_hours)
    fold_times = [puntata_start_time + timedelta(minutes=15 * i) for i in range(fold_count)]
    last_fold_time = fold_times[-1]
    knead_start_time = puntata_start_time - timedelta(minutes=20)
    prep_time = knead_start_time - timedelta(minutes=15)

    def fmt_h(hours: float) -> str:
        total_min = int(round(hours * 60))
        h, m = divmod(total_min, 60)
        if h and m:
            return f"{h} h {m} min"
        return f"{h} h" if h else f"{m} min"

    def hm(t: datetime) -> str:
        return t.strftime("%H:%M")

    def join_pl(items: list[str]) -> str:
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " i " + items[-1]

    steps: list[ScheduleStep] = []

    steps.append(
        ScheduleStep(
            timestamp=prep_time,
            title="Przygotowanie składników & Woda",
            description=(
                "Odmierz mąkę Caputo Nuvola, sól i świeże drożdże. "
                "Schłodź/przygotuj wodę do wyliczonej temperatury. "
                "Rozpuść świeże drożdże w ok. 80% ilości wody."
            ),
            stage_type="prep",
        )
    )

    steps.append(
        ScheduleStep(
            timestamp=knead_start_time,
            title="Mieszanie i wyrabianie (Impastamento)",
            description=(
                f"Masz na to ok. 20 minut – do {hm(puntata_start_time)}. "
                "Wsyp mąkę Caputo Nuvola do misy. Stopniowo wlewaj wodę z drożdżami. "
                "Gdy ciasto się połączy, dodaj sól i powoli dolewaj pozostałe 20% wody (metoda 'a filo'). "
                "Wyrabiaj do uzyskania gładkiego, elastycznego ciasta (test okna glutenowego). "
                "Optymalna temperatura końcowa ciasta: 23-24°C."
            ),
            stage_type="knead",
        )
    )

    rest_left = (puntata_end - timedelta(hours=staglio_hours) - last_fold_time).total_seconds() / 3600
    has_rest_step = rest_left >= 0.15  # skip a "rest" of just a few minutes

    series_word = "serię" if fold_count == 1 else "serie"
    fold_desc = (
        f"Puntata to pierwszy odpoczynek ciasta w temperaturze pokojowej ({inputs.rt_temp_c}°C): "
        f"trwa łącznie {fmt_h(puntata_rt_hours)}, do {hm(puntata_end)}. Ciasto przez ten czas głównie "
        f"leży przykryte. Na początku zrób {fold_count} krótk{'ą' if fold_count == 1 else 'ie'} "
        f"{series_word} złożeń: o {join_pl([hm(t) for t in fold_times])}. "
        "Jedna seria trwa ok. minuty: na lekko naoliwionym blacie chwyć brzeg ciasta, rozciągnij go "
        "i załóż na środek, obróć ciasto i powtórz 3-4 razy (coil fold / slap & fold). "
    )
    if fold_count > 1:
        fold_desc += "Między seriami przykryj ciasto i nic przy nim nie rób. "
    if not has_rest_step:
        fold_desc += "Po ostatniej serii uformuj gładką kulę i zostaw przykrytą do staglio. "
    fold_desc += "Złożenia wzmacniają luźne ciasto o wysokiej hydratacji."

    steps.append(
        ScheduleStep(
            timestamp=puntata_start_time,
            title="Puntata – złożenia wzmacniające (Pieghe di rinforzo)",
            description=fold_desc,
            stage_type="rest",
        )
    )

    if has_rest_step:
        steps.append(
            ScheduleStep(
                timestamp=last_fold_time,
                title="Puntata – ciasto odpoczywa w pojemniku",
                description=(
                    "Zaraz po ostatniej serii złożeń uformuj gładką kulę i przełóż ją do szczelnego, "
                    f"lekko naoliwionego pojemnika. Zostaw przykrytą na {fmt_h(rest_left)} "
                    f"(do {hm(staglio_time)}) – teraz nic przy cieście nie robisz, drożdże powoli startują."
                ),
                stage_type="rest",
            )
        )

    if ct > 0:
        steps.append(
            ScheduleStep(
                timestamp=staglio_time,
                title="Staglio (Kulkowanie) – przed lodówką",
                description=(
                    f"Podziel ciasto szpachelką na równe porcje po {inputs.ball_weight_g:.0f}g. "
                    "Wykonaj staranną pirlaturę (zamknięcie kuli od spodu), aby napiąć powierzchnię. "
                    "Ułóż kulki w szczelnych pojemnikach lub skrzynce (cassetta) z odstępami – w lodówce urosną."
                ),
                stage_type="staglio",
            )
        )
        steps.append(
            ScheduleStep(
                timestamp=fridge_in_time,
                title="Maturazione a freddo (Kulki do lodówki)",
                description=(
                    f"Wstaw szczelnie zamknięte kulki do lodówki ({inputs.ct_temp_c}°C) na {fmt_h(ct)}. "
                    "W tym czasie enzymy (proteazy i amylazy) rozbijają skrobie na cukry proste, "
                    "budując głęboki smak i zapewniając lekkość trawienia."
                ),
                stage_type="cold",
            )
        )
        steps.append(
            ScheduleStep(
                timestamp=appretto_start,
                title="Wyjęcie kulek z lodówki & Appretto",
                description=(
                    "Wyjmij pojemniki z kulkami, ale ich NIE otwieraj i nie przekładaj kulek. "
                    f"Zostaw je w temperaturze pokojowej ({inputs.rt_temp_c}°C) na {fmt_h(appretto_hours)}. "
                    "Kulki muszą się ogrzać do min. 18-20°C, zrelaksować i wyraźnie urosnąć – "
                    "zimne ciasto kurczy się i rwie przy rozciąganiu."
                ),
                stage_type="rest",
            )
        )
    else:
        steps.append(
            ScheduleStep(
                timestamp=staglio_time,
                title="Staglio (Kulkowanie)",
                description=(
                    f"Podziel wyrośnięte ciasto na kęsy po {inputs.ball_weight_g:.0f}g. "
                    "Wykonaj pirlaturę i ułóż kulki w szczelnym pojemniku lub skrzynce (cassetta) z odstępami."
                ),
                stage_type="staglio",
            )
        )
        steps.append(
            ScheduleStep(
                timestamp=appretto_start,
                title="Appretto (Końcowe wyrastanie kulek)",
                description=(
                    f"Pozostaw kulki pod przykryciem w temperaturze pokojowej ({inputs.rt_temp_c}°C) "
                    f"na {fmt_h(appretto_hours)}. Kulki zrelaksują się i wyraźnie urosną, tworząc puszyste cornicione."
                ),
                stage_type="rest",
            )
        )

    steps.append(
        ScheduleStep(
            timestamp=bake_time - timedelta(minutes=45),
            title="Rozgrzewanie pieca do pizzy",
            description=(
                "Rozgrzej piec do temperatury 430-480°C (piec dedykowany do pizzy) "
                "lub 275-300°C z kamieniem/stalą i funkcją grill (piekarnik domowy). "
                "Płyta szamotowa / biscotto musi być dogrzana na wskroś."
            ),
            stage_type="bake",
        )
    )

    steps.append(
        ScheduleStep(
            timestamp=bake_time,
            title="Stesura, Formowanie & Pieczenie (Pizza contemporanea!)",
            description=(
                "Wyjmij kulkę szpachelką na podsypkę z semoli rimacinata. "
                "Rozciągaj opuszkami palców, wypychając powietrze ZE ŚRODKA DO BRZEGÓW. "
                "Nigdy nie dotykaj rantu (cornicione)! Nałóż sos, mozzarellę i piecz 60-90s (piec 450°C)."
            ),
            stage_type="bake",
        )
    )

    # Keep chronological order (e.g. oven preheat can fall before appretto
    # starts when RT is very short). sort() is stable, so ties keep their order.
    steps.sort(key=lambda s: s.timestamp)
    return steps


def calculate_pizza_recipe(inputs: PizzaCalculationInput) -> PizzaCalculationResult:
    """Calculate the complete ingredient formula and expert advice for Caputo Nuvola dough."""
    total_dough_weight = float(inputs.ball_count * inputs.ball_weight_g)

    hydration_fraction = inputs.hydration_pct / 100.0
    salt_fraction = inputs.salt_pct / 100.0
    oil_fraction = inputs.oil_pct / 100.0

    yeast_fraction_pct, effective_rt = calculate_fresh_yeast_pct(
        rt_hours=inputs.rt_hours,
        ct_hours=inputs.ct_hours,
        rt_temp_c=inputs.rt_temp_c,
        ct_temp_c=inputs.ct_temp_c,
        hydration_fraction=hydration_fraction,
        salt_fraction=salt_fraction,
    )
    yeast_fraction = yeast_fraction_pct / 100.0

    # Baker's percentages formula: Total Weight = Flour * (1 + H + S + Y + O)
    baker_total_multiplier = (
        1.0 + hydration_fraction + salt_fraction + yeast_fraction + oil_fraction
    )
    flour_weight = total_dough_weight / baker_total_multiplier
    water_weight = flour_weight * hydration_fraction
    fresh_yeast_weight = flour_weight * yeast_fraction
    salt_weight = flour_weight * salt_fraction
    oil_weight = flour_weight * oil_fraction

    water_temp = calculate_water_temperature(
        rt_temp_c=inputs.rt_temp_c,
        knead_method=inputs.knead_method,
    )

    warnings: list[str] = []
    pro_tips: list[str] = []

    # Caputo Nuvola domain checks (W 270-290, P/L 0.50-0.60)
    total_fermentation_hours = inputs.rt_hours + inputs.ct_hours

    # Mulino Caputo (Nuvola product page): ideally ~72 h for a classic dough,
    # i.e. ~48 h in the fridge + ~24 h at ~22 °C. Warn only beyond that.
    if total_fermentation_hours > 72.0 or inputs.ct_hours > 48.0:
        warnings.append(
            "Mulino Caputo podaje dla Nuvoli ok. 72 h dojrzewania łącznie (ok. 48 h w lodówce "
            f"+ ok. 24 h w ~22°C). Plan {inputs.ct_hours:.0f} h w lodówce / {total_fermentation_hours:.0f} h łącznie "
            "wychodzi poza to okno – grozi nadmierną proteolizą (ciasto słabnie i się rwie). "
            "Pilnuj, by lodówka miała stabilnie 3-4°C."
        )
    elif total_fermentation_hours < 8.0 and inputs.ct_hours == 0:
        warnings.append(
            "Krótka fermentacja (< 8h) w temperaturze pokojowej wymaga więcej drożdży. "
            "Ciasto będzie smaczne, ale nie osiągnie pełnej dojrzałości enzymatycznej typowej dla stylu canotto."
        )

    if inputs.hydration_pct > 73.0:
        warnings.append(
            f"Hydratacja {inputs.hydration_pct:.1f}% to poziom zaawansowany. "
            "Caputo Nuvola doskonale pije wodę, ale wymaga dolewania wody stopniowo ('a filo') "
            "oraz 2-3 serii złożeń typu coil fold."
        )
    elif inputs.hydration_pct < 65.0:
        pro_tips.append(
            "Nuvola dobrze znosi wyższą hydratację – przepisy na tej mące zwykle mieszczą się "
            "w ok. 63-75%, najczęściej ok. 70%. Przy niższej hydratacji cornicione będzie mniej puszyste."
        )

    if inputs.ct_hours > 0 and inputs.rt_hours < 3.0:
        warnings.append(
            f"Czas RT wynosi tylko {inputs.rt_hours:.1f}h. Kulki wyjęte z lodówki potrzebują "
            "min. 3-4 godzin, aby osiągnąć temperaturę pokojową (18-20°C). Zimne ciasto będzie się kurczyć i rwać!"
        )

    if water_temp <= 4.0:
        pro_tips.append(
            f"Wyliczona temp. wody wynosi {water_temp:.1f}°C. Użyj wody z lodówki z kostkami lodu, "
            "aby zapobiec przegrzaniu ciasta podczas wyrabiania w mikserze."
        )
    elif water_temp >= 22.0:
        pro_tips.append(
            f"Wyliczona temp. wody wynosi {water_temp:.1f}°C. Użyj wody w temperaturze pokojowej / lekko letniej."
        )

    if inputs.oil_pct > 0:
        pro_tips.append(
            "Oliwa w cieście (1-2%) to doskonały dodatek do piekarników domowych (250-300°C) – "
            "zwiększa miękkość miąższu i zapobiega wysuszeniu. W piecu 450-500°C jest zbędna."
        )

    schedule = generate_schedule(inputs, inputs.target_bake_time)

    return PizzaCalculationResult(
        total_dough_weight_g=round(total_dough_weight, 1),
        flour_g=round(flour_weight, 1),
        water_g=round(water_weight, 1),
        fresh_yeast_g=round(fresh_yeast_weight, 2),
        salt_g=round(salt_weight, 1),
        oil_g=round(oil_weight, 1),
        hydration_pct=inputs.hydration_pct,
        salt_pct=inputs.salt_pct,
        oil_pct=inputs.oil_pct,
        fresh_yeast_pct=round(yeast_fraction_pct, 4),
        effective_rt_hours=round(effective_rt, 1),
        recommended_water_temp_c=water_temp,
        warnings=warnings,
        pro_tips=pro_tips,
        schedule=schedule,
    )
