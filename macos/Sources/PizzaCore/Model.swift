// Neapolitan pizza dough calculation engine.
//
// A direct port of model.py from the Python version: calibrated for Caputo
// Nuvola flour (W 270-290, P/L 0.50-0.60) and fresh yeast, using the TXCraig1
// fermentation curve with Arrhenius temperature scaling.

import Foundation

public enum KneadMethod: String, CaseIterable, Codable, Sendable, Identifiable {
    case hand
    case spiral
    case standMixer = "stand_mixer"
    case foodProcessor = "food_processor"

    public var id: String { rawValue }

    /// Temperature rise of the dough during kneading, in °C.
    public var friction: Double {
        switch self {
        case .hand: 1.5
        case .spiral: 4.0
        case .standMixer: 7.5
        case .foodProcessor: 12.0
        }
    }

    public var label: String {
        switch self {
        case .hand: "Ręcznie"
        case .spiral: "Mieszałka spiralna"
        case .standMixer: "Mikser planetarny"
        case .foodProcessor: "Robot kuchenny / malakser"
        }
    }
}

public enum StageType: String, Codable, Sendable {
    case prep, knead, rest, cold, staglio, bake
}

public struct PizzaInput: Codable, Equatable, Sendable {
    public var ballCount: Int = 4
    public var ballWeightG: Double = 270
    public var rtHours: Double = 4
    public var ctHours: Double = 20
    public var rtTempC: Double = 21
    public var ctTempC: Double = 4
    public var hydrationPct: Double = 70
    public var saltPct: Double = 2.8
    /// 0 % is authentic AVPN; 1-2 % helps in home ovens below 350 °C.
    public var oilPct: Double = 0
    public var kneadMethod: KneadMethod = .standMixer
    public var targetBakeTime: Date? = nil

    public init() {}
}

public struct ScheduleStep: Identifiable, Equatable, Sendable {
    public var id: Int
    public var timestamp: Date
    public var title: String
    public var description: String
    public var stage: StageType
}

public struct PizzaResult: Equatable, Sendable {
    public var totalDoughWeightG: Double
    public var flourG: Double
    public var waterG: Double
    public var freshYeastG: Double
    public var saltG: Double
    public var oilG: Double

    public var hydrationPct: Double
    public var saltPct: Double
    public var oilPct: Double
    public var freshYeastPct: Double
    public var effectiveRTHours: Double
    public var recommendedWaterTempC: Double

    public var warnings: [String]
    public var proTips: [String]
    public var schedule: [ScheduleStep]
}

/// Python's round(): half-to-even.
func pyRound(_ x: Double, _ digits: Int) -> Double {
    let m = pow(10.0, Double(digits))
    return (x * m).rounded(.toNearestOrEven) / m
}

/// Python's str(float) for the values used here (e.g. 21.0, 21.5).
func pyStr(_ x: Double) -> String { "\(x)" }

func fmt(_ format: String, _ args: CVarArg...) -> String {
    String(format: format, locale: Locale(identifier: "en_US_POSIX"), arguments: args)
}

/// Fresh yeast as a baker's percentage of the flour, plus the effective RT hours.
public func freshYeastPercent(
    rtHours: Double,
    ctHours: Double,
    rtTempC: Double = 21,
    ctTempC: Double = 4,
    hydrationFraction: Double = 0.70,
    saltFraction: Double = 0.028
) -> (pct: Double, effectiveRTHours: Double) {
    // Metabolic rate relative to 20 °C: r(T) = exp(0.122 * (T - 20)).
    // At ~4 °C yeast is semi-dormant: gas production drops to ~8-10 %.
    let rRT = exp(0.122 * (rtTempC - 20))
    let dormancy = ctTempC <= 5 ? 0.65 : 0.85
    let rCT = exp(0.122 * (ctTempC - 20)) * dormancy

    // Cold hours expressed as equivalent hours at room temperature.
    let relativeCTRate = max(0.01, rCT / max(0.1, rRT))
    let effective = max(0.5, rtHours + relativeCTRate * ctHours)

    // Craig's power-law fit for fresh yeast at 20 °C, scaled to room temperature.
    var pct = 2.5523 * pow(effective, -1.198) * exp(-0.122 * (rtTempC - 20))

    // Salt inhibits yeast; higher hydration helps it.
    let saltFactor = 1 + 0.15 * ((saltFraction - 0.028) / 0.01)
    let hydrationFactor = 1 - 0.35 * (hydrationFraction - 0.70)
    pct *= saltFactor * hydrationFactor

    // Between 0.015 % (0.15 g/kg) and 1.2 % (12 g/kg).
    pct = max(0.015, min(1.20, pct))
    return (pct, effective)
}

/// Water temperature from the dough temperature balance:
/// T_water = 3 * T_dough - (T_room + T_flour + T_friction), flour at room temperature.
public func waterTemperature(rtTempC: Double, knead: KneadMethod = .standMixer, targetDoughTempC: Double = 23.5) -> Double {
    pyRound(3 * targetDoughTempC - (rtTempC + rtTempC + knead.friction), 1)
}

/// The nearest 19:00 that still leaves time for the whole schedule.
public func defaultBakeTime(rtHours: Double, ctHours: Double, now: Date = .now, calendar: Calendar = .current) -> Date {
    var target = calendar.date(bySettingHour: 19, minute: 0, second: 0, of: now) ?? now
    let needed = (rtHours + ctHours + 1) * 3600
    while target.addingTimeInterval(-needed) < now {
        target = calendar.date(byAdding: .day, value: 1, to: target) ?? target.addingTimeInterval(86400)
    }
    return target
}

func hours(_ h: Double) -> TimeInterval { h * 3600 }
func minutes(_ m: Double) -> TimeInterval { m * 60 }

/// "4 h 30 min", "4 h", "45 min".
func formatHours(_ h: Double) -> String {
    let total = Int((h * 60).rounded(.toNearestOrEven))
    let (hh, mm) = total.quotientAndRemainder(dividingBy: 60)
    if hh != 0 && mm != 0 { return "\(hh) h \(mm) min" }
    return hh != 0 ? "\(hh) h" : "\(mm) min"
}

/// "a", "a i b", "a, b i c".
func joinPL(_ items: [String]) -> String {
    items.count == 1 ? items[0] : items.dropLast().joined(separator: ", ") + " i " + items[items.count - 1]
}

/// Step-by-step schedule ending at the bake time.
public func makeSchedule(_ inp: PizzaInput, bakeTime: Date? = nil, calendar: Calendar = .current) -> [ScheduleStep] {
    let bake = bakeTime ?? defaultBakeTime(rtHours: inp.rtHours, ctHours: inp.ctHours, calendar: calendar)
    let totalRT = inp.rtHours
    let ct = inp.ctHours

    // RT is split into puntata (bulk rise with folds, right after kneading) and
    // appretto (final rise of the balls before baking). With cold maturation the
    // dough is balled BEFORE the fridge.
    var apprettoH: Double
    var puntataH: Double
    if ct > 0 {
        apprettoH = min(4, max(3, totalRT - 2))
        puntataH = totalRT - apprettoH
        if puntataH < 0.75 {
            puntataH = totalRT * 0.25
            apprettoH = totalRT - puntataH
        }
    } else {
        apprettoH = max(2, totalRT * 0.6)
        puntataH = max(1, totalRT - apprettoH)
        // Never stretch the plan beyond the RT the yeast was calculated for.
        if apprettoH + puntataH > totalRT {
            apprettoH = totalRT * 0.6
            puntataH = totalRT - apprettoH
        }
    }

    // Folds at the start of the puntata, every 15 min.
    let foldWindowMin = min(30, puntataH * 60 * 0.5)
    let foldCount = min(3, 1 + Int((foldWindowMin / 15).rounded(.down)))
    let lastFoldOffsetH = Double(foldCount - 1) * 0.25
    // Staglio in the last ~15-20 min of the puntata.
    let staglioH = min(1.0 / 3.0, (puntataH - lastFoldOffsetH) * 0.5)

    let apprettoStart = bake.addingTimeInterval(-hours(apprettoH))
    let fridgeIn = apprettoStart.addingTimeInterval(-hours(ct))
    let puntataEnd = fridgeIn
    let puntataStart = puntataEnd.addingTimeInterval(-hours(puntataH))
    let staglioTime = puntataEnd.addingTimeInterval(-hours(staglioH))
    let foldTimes = (0..<foldCount).map { puntataStart.addingTimeInterval(minutes(15 * Double($0))) }
    let lastFold = foldTimes[foldTimes.count - 1]
    let kneadStart = puntataStart.addingTimeInterval(-minutes(20))
    let prepTime = kneadStart.addingTimeInterval(-minutes(15))

    let hmFormatter = DateFormatter()
    hmFormatter.calendar = calendar
    hmFormatter.timeZone = calendar.timeZone
    hmFormatter.locale = Locale(identifier: "en_US_POSIX")
    hmFormatter.dateFormat = "HH:mm"
    func hm(_ d: Date) -> String { hmFormatter.string(from: d) }

    let rtTemp = pyStr(inp.rtTempC)
    let ballWeight = fmt("%.0f", inp.ballWeightG)
    var steps: [(Date, String, String, StageType)] = []

    steps.append((prepTime, "Przygotowanie składników & Woda",
        "Odmierz mąkę Caputo Nuvola, sól i świeże drożdże. "
        + "Schłodź/przygotuj wodę do wyliczonej temperatury. "
        + "Rozpuść świeże drożdże w ok. 80% ilości wody.", .prep))

    steps.append((kneadStart, "Mieszanie i wyrabianie (Impastamento)",
        "Masz na to ok. 20 minut – do \(hm(puntataStart)). "
        + "Wsyp mąkę Caputo Nuvola do misy. Stopniowo wlewaj wodę z drożdżami. "
        + "Gdy ciasto się połączy, dodaj sól i powoli dolewaj pozostałe 20% wody (metoda 'a filo'). "
        + "Wyrabiaj do uzyskania gładkiego, elastycznego ciasta (test okna glutenowego). "
        + "Optymalna temperatura końcowa ciasta: 23-24°C.", .knead))

    let restLeft = puntataEnd.addingTimeInterval(-hours(staglioH)).timeIntervalSince(lastFold) / 3600
    let hasRestStep = restLeft >= 0.15

    let seriesWord = foldCount == 1 ? "serię" : "serie"
    var foldDesc = "Puntata to pierwszy odpoczynek ciasta w temperaturze pokojowej (\(rtTemp)°C): "
        + "trwa łącznie \(formatHours(puntataH)), do \(hm(puntataEnd)). Ciasto przez ten czas głównie "
        + "leży przykryte. Na początku zrób \(foldCount) krótk\(foldCount == 1 ? "ą" : "ie") "
        + "\(seriesWord) złożeń: o \(joinPL(foldTimes.map(hm))). "
        + "Jedna seria trwa ok. minuty: na lekko naoliwionym blacie chwyć brzeg ciasta, rozciągnij go "
        + "i załóż na środek, obróć ciasto i powtórz 3-4 razy (coil fold / slap & fold). "
    if foldCount > 1 { foldDesc += "Między seriami przykryj ciasto i nic przy nim nie rób. " }
    if !hasRestStep { foldDesc += "Po ostatniej serii uformuj gładką kulę i zostaw przykrytą do staglio. " }
    foldDesc += "Złożenia wzmacniają luźne ciasto o wysokiej hydratacji."
    steps.append((puntataStart, "Puntata – złożenia wzmacniające (Pieghe di rinforzo)", foldDesc, .rest))

    if hasRestStep {
        steps.append((lastFold, "Puntata – ciasto odpoczywa w pojemniku",
            "Zaraz po ostatniej serii złożeń uformuj gładką kulę i przełóż ją do szczelnego, "
            + "lekko naoliwionego pojemnika. Zostaw przykrytą na \(formatHours(restLeft)) "
            + "(do \(hm(staglioTime))) – teraz nic przy cieście nie robisz, drożdże powoli startują.", .rest))
    }

    if ct > 0 {
        steps.append((staglioTime, "Staglio (Kulkowanie) – przed lodówką",
            "Podziel ciasto szpachelką na równe porcje po \(ballWeight)g. "
            + "Wykonaj staranną pirlaturę (zamknięcie kuli od spodu), aby napiąć powierzchnię. "
            + "Ułóż kulki w szczelnych pojemnikach lub skrzynce (cassetta) z odstępami – w lodówce urosną.", .staglio))
        steps.append((fridgeIn, "Maturazione a freddo (Kulki do lodówki)",
            "Wstaw szczelnie zamknięte kulki do lodówki (\(pyStr(inp.ctTempC))°C) na \(formatHours(ct)). "
            + "W tym czasie enzymy (proteazy i amylazy) rozbijają skrobie na cukry proste, "
            + "budując głęboki smak i zapewniając lekkość trawienia.", .cold))
        steps.append((apprettoStart, "Wyjęcie kulek z lodówki & Appretto",
            "Wyjmij pojemniki z kulkami, ale ich NIE otwieraj i nie przekładaj kulek. "
            + "Zostaw je w temperaturze pokojowej (\(rtTemp)°C) na \(formatHours(apprettoH)). "
            + "Kulki muszą się ogrzać do min. 18-20°C, zrelaksować i wyraźnie urosnąć – "
            + "zimne ciasto kurczy się i rwie przy rozciąganiu.", .rest))
    } else {
        steps.append((staglioTime, "Staglio (Kulkowanie)",
            "Podziel wyrośnięte ciasto na kęsy po \(ballWeight)g. "
            + "Wykonaj pirlaturę i ułóż kulki w szczelnym pojemniku lub skrzynce (cassetta) z odstępami.", .staglio))
        steps.append((apprettoStart, "Appretto (Końcowe wyrastanie kulek)",
            "Pozostaw kulki pod przykryciem w temperaturze pokojowej (\(rtTemp)°C) "
            + "na \(formatHours(apprettoH)). Kulki zrelaksują się i wyraźnie urosną, tworząc puszyste cornicione.", .rest))
    }

    steps.append((bake.addingTimeInterval(-minutes(45)), "Rozgrzewanie pieca do pizzy",
        "Rozgrzej piec do temperatury 430-480°C (piec dedykowany do pizzy) "
        + "lub 275-300°C z kamieniem/stalą i funkcją grill (piekarnik domowy). "
        + "Płyta szamotowa / biscotto musi być dogrzana na wskroś.", .bake))

    steps.append((bake, "Stesura, Formowanie & Pieczenie (Pizza contemporanea!)",
        "Wyjmij kulkę szpachelką na podsypkę z semoli rimacinata. "
        + "Rozciągaj opuszkami palców, wypychając powietrze ZE ŚRODKA DO BRZEGÓW. "
        + "Nigdy nie dotykaj rantu (cornicione)! Nałóż sos, mozzarellę i piecz 60-90s (piec 450°C).", .bake))

    // Chronological, stable for ties (oven preheat can precede appretto when RT is short).
    return steps.enumerated()
        .sorted { ($0.element.0, $0.offset) < ($1.element.0, $1.offset) }
        .enumerated()
        .map { i, s in
            ScheduleStep(id: i, timestamp: s.element.0, title: s.element.1, description: s.element.2, stage: s.element.3)
        }
}

/// Complete formula, advice and schedule.
public func calculateRecipe(_ inp: PizzaInput, calendar: Calendar = .current) -> PizzaResult {
    let total = Double(inp.ballCount) * inp.ballWeightG
    let h = inp.hydrationPct / 100
    let s = inp.saltPct / 100
    let o = inp.oilPct / 100

    let yeast = freshYeastPercent(
        rtHours: inp.rtHours, ctHours: inp.ctHours,
        rtTempC: inp.rtTempC, ctTempC: inp.ctTempC,
        hydrationFraction: h, saltFraction: s
    )
    let y = yeast.pct / 100

    // Baker's percentages: total = flour * (1 + H + S + Y + O).
    let flour = total / (1 + h + s + y + o)
    let waterTemp = waterTemperature(rtTempC: inp.rtTempC, knead: inp.kneadMethod)

    var warnings: [String] = []
    var tips: [String] = []
    let totalFerment = inp.rtHours + inp.ctHours

    // Mulino Caputo: ideally ~72 h for Nuvola (~48 h fridge + ~24 h at ~22 °C).
    if totalFerment > 72 || inp.ctHours > 48 {
        warnings.append(
            "Mulino Caputo podaje dla Nuvoli ok. 72 h dojrzewania łącznie (ok. 48 h w lodówce "
            + "+ ok. 24 h w ~22°C). Plan \(fmt("%.0f", inp.ctHours)) h w lodówce / \(fmt("%.0f", totalFerment)) h łącznie "
            + "wychodzi poza to okno – grozi nadmierną proteolizą (ciasto słabnie i się rwie). "
            + "Pilnuj, by lodówka miała stabilnie 3-4°C."
        )
    } else if totalFerment < 8 && inp.ctHours == 0 {
        warnings.append(
            "Krótka fermentacja (< 8h) w temperaturze pokojowej wymaga więcej drożdży. "
            + "Ciasto będzie smaczne, ale nie osiągnie pełnej dojrzałości enzymatycznej typowej dla stylu canotto."
        )
    }

    if inp.hydrationPct > 73 {
        warnings.append(
            "Hydratacja \(fmt("%.1f", inp.hydrationPct))% to poziom zaawansowany. "
            + "Caputo Nuvola doskonale pije wodę, ale wymaga dolewania wody stopniowo ('a filo') "
            + "oraz 2-3 serii złożeń typu coil fold."
        )
    } else if inp.hydrationPct < 65 {
        tips.append(
            "Nuvola dobrze znosi wyższą hydratację – przepisy na tej mące zwykle mieszczą się "
            + "w ok. 63-75%, najczęściej ok. 70%. Przy niższej hydratacji cornicione będzie mniej puszyste."
        )
    }

    if inp.ctHours > 0 && inp.rtHours < 3 {
        warnings.append(
            "Czas RT wynosi tylko \(fmt("%.1f", inp.rtHours))h. Kulki wyjęte z lodówki potrzebują "
            + "min. 3-4 godzin, aby osiągnąć temperaturę pokojową (18-20°C). Zimne ciasto będzie się kurczyć i rwać!"
        )
    }

    if waterTemp <= 4 {
        tips.append(
            "Wyliczona temp. wody wynosi \(fmt("%.1f", waterTemp))°C. Użyj wody z lodówki z kostkami lodu, "
            + "aby zapobiec przegrzaniu ciasta podczas wyrabiania w mikserze."
        )
    } else if waterTemp >= 22 {
        tips.append(
            "Wyliczona temp. wody wynosi \(fmt("%.1f", waterTemp))°C. Użyj wody w temperaturze pokojowej / lekko letniej."
        )
    }

    if inp.oilPct > 0 {
        tips.append(
            "Oliwa w cieście (1-2%) to doskonały dodatek do piekarników domowych (250-300°C) – "
            + "zwiększa miękkość miąższu i zapobiega wysuszeniu. W piecu 450-500°C jest zbędna."
        )
    }

    return PizzaResult(
        totalDoughWeightG: pyRound(total, 1),
        flourG: pyRound(flour, 1),
        waterG: pyRound(flour * h, 1),
        freshYeastG: pyRound(flour * y, 2),
        saltG: pyRound(flour * s, 1),
        oilG: pyRound(flour * o, 1),
        hydrationPct: inp.hydrationPct,
        saltPct: inp.saltPct,
        oilPct: inp.oilPct,
        freshYeastPct: pyRound(yeast.pct, 4),
        effectiveRTHours: pyRound(yeast.effectiveRTHours, 1),
        recommendedWaterTempC: waterTemp,
        warnings: warnings,
        proTips: tips,
        schedule: makeSchedule(inp, bakeTime: inp.targetBakeTime, calendar: calendar)
    )
}
