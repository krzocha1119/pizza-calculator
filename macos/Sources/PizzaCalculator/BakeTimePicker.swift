import PizzaCore
import SwiftUI

/// Bake time as two plain choices (day, half-hour slot) plus a status line that
/// says when to start and offers the earliest feasible time when the plan is too tight.
struct BakeTimePicker: View {
    @Environment(RecipeStore.self) private var store
    private let calendar = Calendar.current

    var body: some View {
        TimelineView(.everyMinute) { context in
            let now = context.date
            let lead = leadTime
            let earliest = earliestBakeTime(now: now, lead: lead)

            Picker("Dzień", selection: dayBinding) {
                ForEach(dayOptions(now: now), id: \.self) { day in
                    Text(dayLabel(day, now: now, tooEarly: endOfDay(day) < earliest)).tag(day)
                }
            }

            Picker("Godzina", selection: minuteBinding) {
                ForEach(minuteOptions, id: \.self) { m in
                    Text(String(format: "%02d:%02d", m / 60, m % 60)).tag(m)
                }
            }

            status(now: now, lead: lead, earliest: earliest)
        }
    }

    // MARK: Status

    @ViewBuilder
    private func status(now: Date, lead: TimeInterval, earliest: Date) -> some View {
        let start = store.bakeTime.addingTimeInterval(-lead)
        if start < now {
            VStack(alignment: .leading, spacing: 8) {
                Label("Nie zdążysz: przygotowania musiałyby ruszyć \(start.formatted(.relative(presentation: .named))).",
                      systemImage: "clock.badge.exclamationmark")
                    .foregroundStyle(.red)
                Button("Ustaw najwcześniejszy: \(short(earliest))") { store.bakeTime = earliest }
            }
        } else {
            LabeledContent("Start przygotowań") {
                VStack(alignment: .trailing, spacing: 2) {
                    Text(short(start))
                    Text(start.formatted(.relative(presentation: .named)))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    // MARK: Time maths

    /// How long before baking the schedule starts (independent of the bake time itself).
    private var leadTime: TimeInterval {
        guard let first = store.result.schedule.first else { return 0 }
        return store.bakeTime.timeIntervalSince(first.timestamp)
    }

    /// now + lead, rounded up to the next half hour.
    private func earliestBakeTime(now: Date, lead: TimeInterval) -> Date {
        let t = now.addingTimeInterval(lead + 5 * 60)  // 5 min to get going
        let slot: TimeInterval = 30 * 60
        return Date(timeIntervalSinceReferenceDate: (t.timeIntervalSinceReferenceDate / slot).rounded(.up) * slot)
    }

    private func endOfDay(_ day: Date) -> Date {
        calendar.date(byAdding: .minute, value: 23 * 60 + 30, to: day) ?? day
    }

    // MARK: Day

    private func dayOptions(now: Date) -> [Date] {
        let today = calendar.startOfDay(for: now)
        var days = (0..<14).compactMap { calendar.date(byAdding: .day, value: $0, to: today) }
        let selected = calendar.startOfDay(for: store.bakeTime)
        if !days.contains(selected) { days.insert(selected, at: selected < today ? 0 : days.count) }
        return days
    }

    private func dayLabel(_ day: Date, now: Date, tooEarly: Bool) -> String {
        let offset = calendar.dateComponents([.day], from: calendar.startOfDay(for: now), to: day).day ?? 0
        let date = day.formatted(.dateTime.day().month(.abbreviated))
        let name: String = switch offset {
        case 0: "Dziś"
        case 1: "Jutro"
        case 2: "Pojutrze"
        default: day.formatted(.dateTime.weekday(.wide)).capitalized
        }
        return "\(name), \(date)" + (tooEarly ? " – za wcześnie" : "")
    }

    private var dayBinding: Binding<Date> {
        Binding(
            get: { calendar.startOfDay(for: store.bakeTime) },
            set: { day in
                let m = minuteOfDay(store.bakeTime)
                store.bakeTime = calendar.date(byAdding: .minute, value: m, to: day) ?? day
            }
        )
    }

    // MARK: Time of day

    /// Half-hour slots 10:00–23:30, plus the current value if it is off-grid.
    private var minuteOptions: [Int] {
        var slots = Array(stride(from: 10 * 60, through: 23 * 60 + 30, by: 30))
        let current = minuteOfDay(store.bakeTime)
        if !slots.contains(current) { slots.append(current); slots.sort() }
        return slots
    }

    private func minuteOfDay(_ d: Date) -> Int {
        let c = calendar.dateComponents([.hour, .minute], from: d)
        return (c.hour ?? 0) * 60 + (c.minute ?? 0)
    }

    private var minuteBinding: Binding<Int> {
        Binding(
            get: { minuteOfDay(store.bakeTime) },
            set: { m in
                let day = calendar.startOfDay(for: store.bakeTime)
                store.bakeTime = calendar.date(byAdding: .minute, value: m, to: day) ?? store.bakeTime
            }
        )
    }

    private func short(_ d: Date) -> String {
        d.formatted(.dateTime.weekday(.abbreviated).day().month(.abbreviated).hour().minute())
    }
}
