import AppKit
import PizzaCore
import SwiftUI

/// San Marzano tomato-tin red: the one accent colour, used only as control tint.
let pomodoro = Color(red: 0.72, green: 0.20, blue: 0.12)

@main
struct PizzaCalculatorApp: App {
    @NSApplicationDelegateAdaptor private var appDelegate: AppDelegate
    @State private var store = RecipeStore()

    var body: some Scene {
        Window("Kalkulator ciasta – Caputo Nuvola", id: "main") {
            ContentView()
                .environment(store)
                .tint(pomodoro)
                .frame(minWidth: 940, minHeight: 620)
        }
        .defaultSize(width: 1200, height: 800)
        .commands { AppCommands(store: store) }
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

enum Pane: String, CaseIterable, Identifiable {
    case recipe = "Receptura"
    case schedule = "Harmonogram"
    case guide = "Kompendium"

    var id: Self { self }
}

/// Everything the user can set. Persisted between launches (except the bake time).
struct Settings: Codable, Equatable {
    var ballCount = 4
    var ballWeightG = 270.0
    var rtHours = 4.0
    var ctHours = 20.0
    var rtTempC = 21.0
    var ctTempC = 4.0
    var hydrationPct = 70.0
    var saltPct = 2.8
    var useOil = false
    var oilPct = 1.5
    var knead: KneadMethod = .standMixer
}

@MainActor @Observable
final class RecipeStore {
    private static let defaultsKey = "settings.v1"

    var settings: Settings {
        didSet {
            if let data = try? JSONEncoder().encode(settings) {
                UserDefaults.standard.set(data, forKey: Self.defaultsKey)
            }
        }
    }
    var bakeTime: Date
    var pane: Pane {
        didSet { UserDefaults.standard.set(pane.rawValue, forKey: "pane") }
    }
    /// Ingredients ticked off on the weighing list.
    var weighed: Set<String> = []

    init() {
        let saved = UserDefaults.standard.data(forKey: Self.defaultsKey)
            .flatMap { try? JSONDecoder().decode(Settings.self, from: $0) }
        let s = saved ?? Settings()
        settings = s
        pane = UserDefaults.standard.string(forKey: "pane").flatMap(Pane.init(rawValue:)) ?? .recipe
        bakeTime = defaultBakeTime(rtHours: s.rtHours, ctHours: s.ctHours)
    }

    var input: PizzaInput {
        var i = PizzaInput()
        i.ballCount = settings.ballCount
        i.ballWeightG = settings.ballWeightG
        i.rtHours = settings.rtHours
        i.ctHours = settings.ctHours
        i.rtTempC = settings.rtTempC
        i.ctTempC = settings.ctTempC
        i.hydrationPct = settings.hydrationPct
        i.saltPct = settings.saltPct
        i.oilPct = settings.useOil ? settings.oilPct : 0
        i.kneadMethod = settings.knead
        i.targetBakeTime = bakeTime
        return i
    }

    var result: PizzaResult { calculateRecipe(input) }
}

struct AppCommands: Commands {
    let store: RecipeStore

    var body: some Commands {
        CommandGroup(replacing: .newItem) {
            Button("Dodaj harmonogram do Kalendarza…") { addToCalendar(store) }
                .keyboardShortcut("e")
        }
        CommandGroup(after: .pasteboard) {
            Divider()
            Button("Kopiuj recepturę") { copyToPasteboard(recipeText(store)) }
                .keyboardShortcut("c", modifiers: [.command, .shift])
            Button("Kopiuj harmonogram") { copyToPasteboard(scheduleText(store)) }
                .keyboardShortcut("c", modifiers: [.command, .option])
        }
        CommandGroup(before: .sidebar) {
            ForEach(Array(Pane.allCases.enumerated()), id: \.element) { i, pane in
                Button(pane.rawValue) { store.pane = pane }
                    .keyboardShortcut(KeyEquivalent(Character("\(i + 1)")))
            }
            Divider()
        }
    }
}

// MARK: - Formatting

func num(_ x: Double, _ digits: Int) -> String {
    x.formatted(.number.precision(.fractionLength(digits)))
}

/// 1 kulka, 2 kulki, 5 kulek, 22 kulki.
func ballsWord(_ n: Int) -> String {
    if n == 1 { return "kulka" }
    let last = n % 10, lastTwo = n % 100
    return (2...4).contains(last) && !(12...14).contains(lastTwo) ? "kulki" : "kulek"
}

func hoursText(_ h: Double) -> String {
    h == h.rounded() ? "\(Int(h)) h" : "\(num(h, 1)) h"
}
