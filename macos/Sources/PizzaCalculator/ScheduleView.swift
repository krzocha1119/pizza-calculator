import PizzaCore
import SwiftUI

extension StageType {
    var symbol: String {
        switch self {
        case .prep: "scalemass"
        case .knead: "hands.and.sparkles"
        case .rest: "hourglass"
        case .cold: "snowflake"
        case .staglio: "circle.grid.2x2"
        case .bake: "flame"
        }
    }
}

/// Vertical timeline; refreshes every minute so past steps dim and "now" moves.
struct ScheduleView: View {
    @Environment(RecipeStore.self) private var store

    var body: some View {
        let steps = store.result.schedule
        TimelineView(.everyMinute) { context in
            let now = context.date
            let currentID = steps.last { $0.timestamp <= now }?.id
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    Hero(
                        title: "Pieczenie " + store.bakeTime.formatted(.dateTime.weekday(.abbreviated).day().month(.abbreviated).hour().minute()),
                        subtitle: startText(steps, now: now)
                    )
                    VStack(alignment: .leading, spacing: 0) {
                    if let first = steps.first, first.timestamp < now {
                        Note(symbol: "clock.badge.exclamationmark", color: .red,
                             text: "Start wypadłby w przeszłości. Przesuń termin pieczenia albo skróć fermentację.")
                            .padding(.bottom, 24)
                    }
                    ForEach(Array(steps.enumerated()), id: \.element.id) { i, step in
                        let previous = i > 0 ? steps[i - 1] : nil
                        let next = i + 1 < steps.count ? steps[i + 1] : nil
                        TimelineRow(
                            step: step,
                            next: next,
                            showDay: previous.map { !Calendar.current.isDate($0.timestamp, inSameDayAs: step.timestamp) } ?? true,
                            isPast: next.map { $0.timestamp <= now } ?? (step.timestamp < now),
                            isCurrent: step.id == currentID && next != nil
                        )
                    }
                    }
                    .padding(32)
                    .frame(maxWidth: 820, alignment: .leading)
                }
            }
            .ignoresSafeArea(edges: .top)
        }
    }

    private func startText(_ steps: [ScheduleStep], now: Date) -> String {
        guard let first = steps.first else { return "" }
        let when = first.timestamp.formatted(.dateTime.weekday(.wide).hour().minute())
        return first.timestamp < now ? "Start: \(when)"
            : "Zaczynasz \(first.timestamp.formatted(.relative(presentation: .named))), \(when)"
    }
}

struct TimelineRow: View {
    let step: ScheduleStep
    let next: ScheduleStep?
    let showDay: Bool
    let isPast: Bool
    let isCurrent: Bool

    var body: some View {
        HStack(alignment: .top, spacing: 16) {
            VStack(alignment: .trailing, spacing: 2) {
                Text(step.timestamp.formatted(.dateTime.hour(.twoDigits(amPM: .omitted)).minute(.twoDigits)))
                    .font(.title3.weight(.semibold).monospacedDigit())
                if showDay {
                    Text(step.timestamp.formatted(.dateTime.weekday(.abbreviated).day().month(.abbreviated)))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
            .frame(width: 84, alignment: .trailing)
            .padding(.top, 5)

            VStack(spacing: 0) {
                Image(systemName: step.stage.symbol)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(isCurrent ? Color.white : isPast ? Color.secondary : Color.primary)
                    .frame(width: 34, height: 34)
                    .glassEffect(isCurrent ? .regular.tint(pomodoro) : .regular, in: .circle)
                if next != nil {
                    Rectangle()
                        .fill(.separator)
                        .frame(width: 1)
                        .frame(maxHeight: .infinity)
                }
            }

            VStack(alignment: .leading, spacing: 6) {
                HStack(spacing: 8) {
                    Text(step.title).font(.headline)
                    if isCurrent {
                        Text("Teraz")
                            .font(.caption.weight(.semibold))
                            .padding(.horizontal, 9)
                            .padding(.vertical, 3)
                            .foregroundStyle(.white)
                            .glassEffect(.regular.tint(pomodoro))
                    }
                }
                Text(step.description)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                    .textSelection(.enabled)
                if let next, next.timestamp > step.timestamp {
                    Text("Następny krok po \(durationText(next.timestamp.timeIntervalSince(step.timestamp)))")
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                }
            }
            .padding(.bottom, 26)
        }
        .opacity(isPast ? 0.55 : 1)
    }
}

func durationText(_ seconds: TimeInterval) -> String {
    let total = Int((seconds / 60).rounded())
    let (h, m) = total.quotientAndRemainder(dividingBy: 60)
    if h > 0 && m > 0 { return "\(h) h \(m) min" }
    return h > 0 ? "\(h) h" : "\(m) min"
}
