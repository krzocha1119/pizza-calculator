import AppKit
import PizzaCore

func copyToPasteboard(_ text: String) {
    NSPasteboard.general.clearContents()
    NSPasteboard.general.setString(text, forType: .string)
}

@MainActor
func recipeText(_ store: RecipeStore) -> String {
    let r = store.result
    let s = store.settings
    var lines = [
        "Pizza neapolitańska – Caputo Nuvola",
        "\(s.ballCount) \(ballsWord(s.ballCount)) po \(num(s.ballWeightG, 0)) g, razem \(num(r.totalDoughWeightG, 0)) g ciasta",
        "",
        "Składniki:",
    ]
    for i in ingredients(r, s) {
        lines.append("• \(i.name): \(num(i.grams, i.digits)) g (\(i.percent))")
    }
    lines += [
        "",
        "Warunki:",
        "• Woda do wyrabiania: \(num(r.recommendedWaterTempC, 1)) °C",
        "• Temperatura pokojowa \(num(s.rtTempC, 1)) °C: \(hoursText(s.rtHours))",
        "• Lodówka \(num(s.ctTempC, 1)) °C: \(hoursText(s.ctHours))",
        "• Pieczenie: \(store.bakeTime.formatted(date: .complete, time: .shortened))",
    ]
    return lines.joined(separator: "\n")
}

@MainActor
func scheduleText(_ store: RecipeStore) -> String {
    let s = store.settings
    var lines = [
        "Harmonogram pizzy (\(s.ballCount) × \(num(s.ballWeightG, 0)) g)",
        "Pieczenie: \(store.bakeTime.formatted(date: .complete, time: .shortened))",
        "",
    ]
    for step in store.result.schedule {
        lines.append("\(step.timestamp.formatted(date: .abbreviated, time: .shortened)) – \(step.title)")
        lines.append("   \(step.description)")
        lines.append("")
    }
    return lines.joined(separator: "\n")
}

/// iCalendar file with one event per step (each lasting until the next step).
@MainActor
func icsText(_ store: RecipeStore) -> String {
    let steps = store.result.schedule
    let utc = DateFormatter()
    utc.locale = Locale(identifier: "en_US_POSIX")
    utc.timeZone = TimeZone(identifier: "UTC")
    utc.dateFormat = "yyyyMMdd'T'HHmmss'Z'"

    func escape(_ s: String) -> String {
        s.replacingOccurrences(of: "\\", with: "\\\\")
            .replacingOccurrences(of: ";", with: "\\;")
            .replacingOccurrences(of: ",", with: "\\,")
            .replacingOccurrences(of: "\n", with: "\\n")
    }
    /// RFC 5545 line folding (75 octets max).
    func fold(_ line: String) -> String {
        var out = "", current = ""
        for ch in line {
            if (current + String(ch)).utf8.count > 74 {
                out += current + "\r\n "
                current = ""
            }
            current.append(ch)
        }
        return out + current
    }

    let stamp = utc.string(from: .now)
    var lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Kalkulator Pizzy//PL", "CALSCALE:GREGORIAN"]
    for (i, step) in steps.enumerated() {
        let end = i + 1 < steps.count && steps[i + 1].timestamp > step.timestamp
            ? steps[i + 1].timestamp : step.timestamp.addingTimeInterval(15 * 60)
        lines += [
            "BEGIN:VEVENT",
            "UID:\(UUID().uuidString)@pizza-calculator",
            "DTSTAMP:\(stamp)",
            "DTSTART:\(utc.string(from: step.timestamp))",
            "DTEND:\(utc.string(from: end))",
            "SUMMARY:🍕 \(escape(step.title))",
            "DESCRIPTION:\(escape(step.description))",
            "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:\(escape(step.title))", "TRIGGER:PT0M", "END:VALARM",
            "END:VEVENT",
        ]
    }
    lines.append("END:VCALENDAR")
    return lines.map(fold).joined(separator: "\r\n") + "\r\n"
}

/// Writes the schedule as .ics and opens it, so Calendar asks which calendar to import into.
@MainActor
func addToCalendar(_ store: RecipeStore) {
    let url = FileManager.default.temporaryDirectory.appendingPathComponent("Harmonogram pizzy.ics")
    do {
        try icsText(store).write(to: url, atomically: true, encoding: .utf8)
        NSWorkspace.shared.open(url)
    } catch {
        NSAlert(error: error).runModal()
    }
}
