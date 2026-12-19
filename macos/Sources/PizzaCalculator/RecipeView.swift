import PizzaCore
import SwiftUI

struct Ingredient: Identifiable {
    let id: String
    let name: String
    let detail: String
    let percent: String
    let grams: Double
    let digits: Int
}

func ingredients(_ r: PizzaResult, _ s: Settings) -> [Ingredient] {
    let waterStart = r.waterG * 0.8
    var list = [
        Ingredient(id: "flour", name: "Mąka Caputo Nuvola", detail: "Tipo 0 · W 270–290",
                   percent: "100 %", grams: r.flourG, digits: 1),
        Ingredient(id: "water", name: "Woda, \(num(r.recommendedWaterTempC, 1)) °C",
                   detail: "\(num(waterStart, 0)) g na start, \(num(r.waterG - waterStart, 0)) g dolewaj a filo",
                   percent: "\(num(r.hydrationPct, 1)) %", grams: r.waterG, digits: 1),
        Ingredient(id: "yeast", name: "Świeże drożdże", detail: "Rozpuść w wodzie startowej · waga 0,01 g",
                   percent: "\(num(r.freshYeastPct, 3)) %", grams: r.freshYeastG, digits: 2),
        Ingredient(id: "salt", name: "Sól morska drobna", detail: "Dodaj, gdy ciasto się połączy",
                   percent: "\(num(r.saltPct, 1)) %", grams: r.saltG, digits: 1),
    ]
    if s.useOil {
        list.append(Ingredient(id: "oil", name: "Oliwa z oliwek", detail: "Na koniec wyrabiania",
                               percent: "\(num(r.oilPct, 1)) %", grams: r.oilG, digits: 1))
    }
    return list
}

/// First screen: what to weigh, ticked off one by one.
struct RecipeView: View {
    @Environment(RecipeStore.self) private var store

    var body: some View {
        let r = store.result
        let s = store.settings
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                Hero(
                    title: "\(s.ballCount) \(ballsWord(s.ballCount)) po \(num(s.ballWeightG, 0)) g",
                    subtitle: "\(num(r.totalDoughWeightG, 0)) g ciasta · \(num(s.hydrationPct, 1)) % wody · "
                        + "\(hoursText(s.rtHours + s.ctHours)) fermentacji"
                        + (s.ctHours > 0 ? " (\(hoursText(s.ctHours)) w lodówce)" : "")
                )
                VStack(alignment: .leading, spacing: 28) {
                    weighingList(r, s)
                        .padding(.top, -48)
                    process(r, s)
                    notes(r)
                }
                .padding(.horizontal, 32)
                .padding(.bottom, 100)
                .frame(maxWidth: 820, alignment: .leading)
            }
        }
        .ignoresSafeArea(edges: .top)
        .overlay(alignment: .bottom) {
            ActionBar(total: ingredients(r, s).count)
        }
    }

    private func weighingList(_ r: PizzaResult, _ s: Settings) -> some View {
        @Bindable var store = store
        let items = ingredients(r, s)
        return VStack(alignment: .leading, spacing: 14) {
            Text("Do odważenia").font(.title3.weight(.semibold))
            Grid(alignment: .leadingFirstTextBaseline, horizontalSpacing: 14, verticalSpacing: 12) {
                ForEach(items) { item in
                    let done = store.weighed.contains(item.id)
                    GridRow {
                        Image(systemName: done ? "checkmark.circle.fill" : "circle")
                            .font(.title3)
                            .foregroundStyle(done ? Color.accentColor : Color.secondary)
                            .accessibilityLabel(done ? "Odważone" : "Do odważenia")

                        VStack(alignment: .leading, spacing: 2) {
                            Text(item.name)
                                .font(.headline)
                                .strikethrough(done)
                            Text(item.detail)
                                .font(.callout)
                                .foregroundStyle(.secondary)
                        }
                        .gridColumnAlignment(.leading)
                        .frame(maxWidth: .infinity, alignment: .leading)

                        Text(item.percent)
                            .monospacedDigit()
                            .foregroundStyle(.secondary)
                            .gridColumnAlignment(.trailing)

                        Text("\(num(item.grams, item.digits)) g")
                            .font(.system(size: 22, weight: .semibold).monospacedDigit())
                            .foregroundStyle(done ? .secondary : .primary)
                            .gridColumnAlignment(.trailing)
                    }
                    .contentShape(Rectangle())
                    .onTapGesture {
                        withAnimation(.smooth) {
                            if done { store.weighed.remove(item.id) } else { store.weighed.insert(item.id) }
                        }
                    }
                    Divider()
                }
                GridRow {
                    Color.clear.frame(width: 1, height: 1)
                    Text("Razem").font(.headline)
                    Text("")
                    Text("\(num(r.totalDoughWeightG, 0)) g")
                        .font(.system(size: 22, weight: .semibold).monospacedDigit())
                }
            }
            .accessibilityHint("Kliknij wiersz, aby oznaczyć jako odważony")
        }
        .padding(24)
        .glassEffect(.regular, in: .rect(cornerRadius: 26))
    }

    private func process(_ r: PizzaResult, _ s: Settings) -> some View {
        let t = r.recommendedWaterTempC
        let waterNote = t <= 6 ? "woda z lodówki z kostkami lodu"
            : t >= 20 ? "woda pokojowa lub lekko letnia" : "woda schłodzona"
        let kneadStep = r.schedule.first { $0.stage == .knead }
        let long = Date.FormatStyle.dateTime.weekday(.wide).day().month(.wide).hour().minute()
        return VStack(alignment: .leading, spacing: 14) {
            Text("Proces").font(.title3.weight(.semibold))
            VStack(spacing: 10) {
                ProcessRow(label: "Temperatura wody", value: "\(num(t, 1)) °C, \(waterNote)")
                Divider()
                ProcessRow(label: "Ciasto po wyrobieniu",
                           value: "23–24 °C (\(s.knead.label.lowercased()), tarcie +\(num(s.knead.friction, 1)) °C)")
                Divider()
                ProcessRow(label: "Start wyrabiania", value: kneadStep.map { $0.timestamp.formatted(long) } ?? "–")
                Divider()
                ProcessRow(label: "Pieczenie", value: store.bakeTime.formatted(long))
            }
        }
        .padding(24)
        .glassEffect(.regular, in: .rect(cornerRadius: 26))
    }

    @ViewBuilder
    private func notes(_ r: PizzaResult) -> some View {
        let startsInPast = (r.schedule.first?.timestamp ?? .distantFuture) < .now
        VStack(alignment: .leading, spacing: 14) {
            if startsInPast, let first = r.schedule.first {
                Note(symbol: "clock.badge.exclamationmark", color: .red,
                     text: "Harmonogram musiałby się zacząć w przeszłości (\(first.timestamp.formatted(.dateTime.day().month().hour().minute()))). "
                         + "Przesuń pieczenie na później albo skróć fermentację.")
            }
            ForEach(r.warnings, id: \.self) {
                Note(symbol: "exclamationmark.triangle.fill", color: .orange, text: $0)
            }
            ForEach(r.proTips, id: \.self) {
                Note(symbol: "lightbulb", color: .secondary, text: $0)
            }
            if !startsInPast && r.warnings.isEmpty && r.proTips.isEmpty {
                Note(symbol: "checkmark.seal", color: .green,
                     text: "Parametry mieszczą się w oknie dla Caputo Nuvola.")
            }
        }
    }
}

struct Note: View {
    let symbol: String
    let color: Color
    let text: String

    var body: some View {
        Label {
            Text(text).fixedSize(horizontal: false, vertical: true)
        } icon: {
            Image(systemName: symbol).foregroundStyle(color)
        }
        .textSelection(.enabled)
    }
}

struct ProcessRow: View {
    let label: String
    let value: String

    var body: some View {
        HStack(alignment: .firstTextBaseline) {
            Text(label).foregroundStyle(.secondary)
            Spacer(minLength: 16)
            Text(value).monospacedDigit().multilineTextAlignment(.trailing)
        }
    }
}
