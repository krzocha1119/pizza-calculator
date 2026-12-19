import PizzaCore
import SwiftUI

struct ContentView: View {
    @Environment(RecipeStore.self) private var store

    var body: some View {
        @Bindable var store = store
        NavigationSplitView {
            ParametersForm()
                .navigationSplitViewColumnWidth(min: 330, ideal: 360, max: 460)
        } detail: {
            Group {
                switch store.pane {
                case .recipe: RecipeView()
                case .schedule: ScheduleView()
                case .guide: GuideView()
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        }
        .toolbar(removing: .title)
        .toolbar {
            ToolbarItem(placement: .principal) {
                Picker("Widok", selection: $store.pane) {
                    ForEach(Pane.allCases) { Text($0.rawValue).tag($0) }
                }
                .pickerStyle(.segmented)
                .fixedSize()
            }
            ToolbarItem(placement: .primaryAction) {
                Menu {
                    Button("Kopiuj recepturę", systemImage: "list.bullet.clipboard") {
                        copyToPasteboard(recipeText(store))
                    }
                    Button("Kopiuj harmonogram", systemImage: "clock") {
                        copyToPasteboard(scheduleText(store))
                    }
                    Divider()
                    Button("Dodaj harmonogram do Kalendarza…", systemImage: "calendar.badge.plus") {
                        addToCalendar(store)
                    }
                } label: {
                    Label("Udostępnij", systemImage: "square.and.arrow.up")
                }
                .help("Kopiuj recepturę lub harmonogram, dodaj do Kalendarza")
            }
        }
    }
}
