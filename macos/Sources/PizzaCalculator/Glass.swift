import AppKit
import SwiftUI

/// The pizza artwork from the original project (bundled by build-app.sh; absent under `swift run`).
@MainActor let pizzaArt: NSImage? = Bundle.main.url(forResource: "pizza-icon", withExtension: "svg")
    .flatMap(NSImage.init(contentsOf:))

/// Tomato-red header that runs under the toolbar and, via backgroundExtensionEffect,
/// under the floating glass sidebar, so the glass has colour to refract.
struct Hero: View {
    let title: String
    let subtitle: String
    var height: CGFloat = 270

    var body: some View {
        ZStack(alignment: .bottomLeading) {
            pomodoro
                .overlay(alignment: .trailing) {
                    // In an overlay so the artwork never affects the header's size.
                    if let pizzaArt {
                        Image(nsImage: pizzaArt)
                            .resizable()
                            .scaledToFit()
                            .frame(width: height * 1.5, height: height * 1.5)
                            .offset(x: height * 0.45, y: height * 0.25)
                            .accessibilityHidden(true)
                    }
                }
                .clipped()
                .backgroundExtensionEffect()

            VStack(alignment: .leading, spacing: 6) {
                Text(title)
                    .font(.system(size: 34, weight: .bold))
                Text(subtitle)
                    .font(.title3)
                    .opacity(0.85)
            }
            .foregroundStyle(.white)
            .shadow(color: .black.opacity(0.25), radius: 8, y: 2)
            .padding(.horizontal, 36)
            .padding(.bottom, 72)
        }
        .frame(maxWidth: .infinity)
        .frame(height: height)
    }
}

/// Floating bar at the bottom of the recipe: weighing progress plus actions.
/// The "Wyczyść" button morphs out of the counter when something is ticked.
struct ActionBar: View {
    @Environment(RecipeStore.self) private var store
    @Namespace private var glass
    let total: Int

    var body: some View {
        let done = store.weighed.count
        GlassEffectContainer(spacing: 10) {
            HStack(spacing: 10) {
                Label(done == total ? "Wszystko odważone" : "Odważono \(done) z \(total)",
                      systemImage: done == total ? "checkmark.circle.fill" : "scalemass")
                    .monospacedDigit()
                    .padding(.horizontal, 16)
                    .padding(.vertical, 9)
                    .glassEffect(done == total ? .regular.tint(.green.opacity(0.35)) : .regular)
                    .glassEffectID("count", in: glass)

                if done > 0 {
                    Button("Wyczyść", systemImage: "arrow.counterclockwise") {
                        withAnimation(.smooth) { store.weighed = [] }
                    }
                    .buttonStyle(.glass)
                    .tint(.clear)
                    .controlSize(.large)
                    .glassEffectID("clear", in: glass)
                }

                Spacer(minLength: 24)

                Button("Kopiuj recepturę", systemImage: "doc.on.doc") {
                    copyToPasteboard(recipeText(store))
                }
                .buttonStyle(.glass)
                .tint(.clear)
                .controlSize(.large)

                Button("Dodaj do Kalendarza", systemImage: "calendar.badge.plus") {
                    addToCalendar(store)
                }
                .buttonStyle(.glassProminent)
                .controlSize(.large)
            }
        }
        .padding(.horizontal, 24)
        .padding(.bottom, 18)
    }
}
