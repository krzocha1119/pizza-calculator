import PizzaCore
import SwiftUI

/// The sidebar: every input, grouped like System Settings.
struct ParametersForm: View {
    @Environment(RecipeStore.self) private var store

    var body: some View {
        @Bindable var store = store
        let result = store.result

        Form {
            Section("Porcje") {
                ValueRow(
                    title: "Liczba kulek",
                    value: Binding(
                        get: { Double(store.settings.ballCount) },
                        set: { store.settings.ballCount = Int($0) }
                    ),
                    range: 1...40, step: 1, unit: "szt.", slider: true
                )
                ValueRow(title: "Waga kulki", value: $store.settings.ballWeightG,
                         range: 180...360, step: 1, unit: "g", slider: true)
                Picker("Styl", selection: $store.settings.ballWeightG) {
                    Text("Klasyczna 250").tag(250.0)
                    Text("Canotto 270").tag(270.0)
                    Text("Maxi 300").tag(300.0)
                }
                .pickerStyle(.segmented)
            }

            Section {
                Picker("Plan", selection: fermentationPreset) {
                    Text("8 h RT").tag("8/0")
                    Text("4 + 20 h").tag("4/20")
                    Text("4 + 44 h").tag("4/44")
                }
                .pickerStyle(.segmented)
                ValueRow(title: "W temp. pokojowej", value: $store.settings.rtHours,
                         range: 0.5...48, step: 0.5, unit: "h", digits: 1, slider: true)
                    .help("RT: puntata + appretto")
                ValueRow(title: "W lodówce", value: $store.settings.ctHours,
                         range: 0...96, step: 1, unit: "h", slider: true)
                    .help("CT: dojrzewanie kulek w lodówce")
            } header: {
                Text("Fermentacja")
            } footer: {
                Text("Łącznie \(hoursText(store.settings.rtHours + store.settings.ctHours)), "
                     + "co odpowiada ok. \(hoursText(result.effectiveRTHours)) w temp. pokojowej.")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }

            Section {
                ValueRow(title: "Hydratacja", value: $store.settings.hydrationPct,
                         range: 58...80, step: 0.5, unit: "%", digits: 1)
                ValueRow(title: "Sól", value: $store.settings.saltPct,
                         range: 1.8...3.5, step: 0.1, unit: "%", digits: 1)
                Toggle("Oliwa (piekarnik domowy)", isOn: $store.settings.useOil)
                if store.settings.useOil {
                    ValueRow(title: "Oliwa", value: $store.settings.oilPct,
                             range: 0...3, step: 0.5, unit: "%", digits: 1)
                }
            } header: {
                Text("Receptura")
            } footer: {
                Text("Nuvola zwykle 63–75 % wody (najczęściej 70 %). AVPN: 2,8–3,0 % soli. Procenty liczone od mąki.")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }

            Section("Warunki") {
                ValueRow(title: "Temp. pokojowa", value: $store.settings.rtTempC,
                         range: 15...32, step: 0.5, unit: "°C", digits: 1)
                ValueRow(title: "Temp. lodówki", value: $store.settings.ctTempC,
                         range: 2...8, step: 0.5, unit: "°C", digits: 1)
                    .disabled(store.settings.ctHours == 0)
                Picker("Wyrabianie", selection: $store.settings.knead) {
                    ForEach(KneadMethod.allCases) { Text($0.label).tag($0) }
                }
            }

            Section("Pieczenie") {
                BakeTimePicker()
            }
        }
        .formStyle(.grouped)
        .onChange(of: store.settings) { store.weighed = [] }
    }

    private var fermentationPreset: Binding<String> {
        Binding(
            get: {
                let s = store.settings
                let presets: [(Double, Double)] = [(8, 0), (4, 20), (4, 44)]
                return presets.contains { $0 == (s.rtHours, s.ctHours) }
                    ? "\(Int(s.rtHours))/\(Int(s.ctHours))" : ""
            },
            set: { tag in
                let parts = tag.split(separator: "/").compactMap { Double($0) }
                store.settings.rtHours = parts[0]
                store.settings.ctHours = parts[1]
            }
        )
    }
}

/// Label, number field, unit and stepper on one line; optional slider below.
struct ValueRow: View {
    let title: String
    @Binding var value: Double
    let range: ClosedRange<Double>
    let step: Double
    let unit: String
    var digits = 0
    var slider = false

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            LabeledContent(title) {
                HStack(spacing: 6) {
                    TextField(title, value: snapped, format: .number.precision(.fractionLength(digits)))
                        .labelsHidden()
                        .multilineTextAlignment(.trailing)
                        .monospacedDigit()
                        .frame(width: 58)
                    Text(unit)
                        .foregroundStyle(.secondary)
                        .frame(width: 26, alignment: .leading)
                    Stepper(title, value: snapped, in: range, step: step)
                        .labelsHidden()
                }
            }
            if slider {
                Slider(value: snapped, in: range)
                    .labelsHidden()
                    .controlSize(.small)
            }
        }
    }

    /// Clamped to the range and snapped to the step (rounded to 3 decimals to drop float noise).
    private var snapped: Binding<Double> {
        Binding(
            get: { value },
            set: { new in
                let clamped = min(range.upperBound, max(range.lowerBound, new))
                let stepped = (clamped / step).rounded() * step
                let tidy = (stepped * 1000).rounded() / 1000
                if tidy != value { value = tidy }
            }
        )
    }
}
