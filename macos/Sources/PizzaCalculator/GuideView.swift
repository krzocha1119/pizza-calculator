import SwiftUI

struct GuideSection: Identifiable {
    let title: String
    var intro: String? = nil
    var items: [String] = []
    var numbered = false
    var id: String { title }
}

let guideIntro = """
Mąka **Caputo Nuvola Tipo „0”** powstała we współpracy z Vincenzo Capuano, mistrzem pizza contemporanea. \
Jej celem jest napowietrzony, wysoko wyrośnięty rant (*cornicione a canotto*): lekki, chrupiący z zewnątrz i miękki w środku.
"""

let guideSections: [GuideSection] = [
    GuideSection(title: "Specyfikacja mąki Nuvola", items: [
        "**Siła (W): 270–290.** Średnio-wysoka; dobrze utrzymuje pęcherze gazu.",
        "**P/L: 0,50–0,60.** Ciasto jest bardzo rozciągliwe, nie kurczy się przy stesurze i nie rwie pod własnym ciężarem.",
        "**Białko: 12,5 %.** Gluten dobrej jakości pozwala na wysoką hydratację; przepisy na Nuvoli mieszczą się zwykle w 63–75 %, najczęściej ok. 70 %.",
        "**Czas dojrzewania:** według Mulino Caputo idealnie ok. 72 h (ok. 48 h w lodówce + ok. 24 h w ~22 °C). Dłużej grozi degradacją glutenu przez proteolizę.",
    ]),
    GuideSection(title: "Dlaczego świeże drożdże", items: [
        "**Czysty aromat.** Drożdże suche zawierają martwe komórki bogate w glutation, który rozluźnia gluten i daje „chlebowy” posmak.",
        "**Łagodna kinetyka.** W 4 °C świeże drożdże pracują powoli i równo, bez przedwczesnego zakwaszenia ciasta.",
        "**Bez cukru.** Ciasto neapolitańskie nie zawiera cukru ani miodu; drożdże żywią się maltozą uwalnianą ze skrobi przez enzymy mąki.",
    ]),
    GuideSection(
        title: "Bilans temperatur",
        intro: "Ciasto po wyrobieniu (*temperatura di chiusura*) powinno mieć **23–24 °C**. Powyżej 25 °C fermentacja wymyka się spod kontroli, a gluten robi się lepki. Mikser planetarny dodaje ok. 7–8 °C tarcia, więc woda często musi mieć **zaledwie 4–8 °C**.\n\n`T_wody = 3 × T_ciasta − (T_otoczenia + T_mąki + tarcie)`"
    ),
    GuideSection(title: "Wyrabianie metodą „a filo” przy 70 %", items: [
        "**Baza.** Wlej 80 % zimnej wody, rozpuść w niej drożdże, wsyp całą mąkę.",
        "**Incordatura.** 3–4 minuty na 1. biegu, aż mąka wchłonie wodę i powstanie jednolita masa.",
        "**Sól.** Wsyp sól morską; ściąga i wzmacnia siatkę glutenową.",
        "**A filo.** Na 2. biegu dolewaj pozostałe 20 % wody cienkim strumieniem w 3–4 porcjach. Kolejną porcję dopiero, gdy ciasto wchłonie poprzednią i odklei się od misy.",
        "**Test okna.** Dobrze wyrobione ciasto da się rozciągnąć w cienką, przezroczystą membranę.",
    ], numbered: true),
    GuideSection(
        title: "Składania wzmacniające (pieghe di rinforzo)",
        intro: "Na początku puntaty zrób 2–3 serie złożeń *coil fold* lub *slap & fold* co 15 minut na lekko naoliwionym blacie. To one budują napięcie powierzchni przy wysokiej hydratacji."
    ),
    GuideSection(title: "Staglio, pirlatura i appretto", items: [
        "**Staglio.** Porcjuj szpachelką, nie szarp ciasta rękami. Przy dojrzewaniu w lodówce kulkuj **pod koniec puntaty, przed lodówką**: zimny blok jest sztywny, a świeże kulki potrzebowałyby potem 5–6 h na rozluźnienie.",
        "**Pirlatura.** Zwiń kęs w kulkę, naciągając powierzchnię ruchem obrotowym po blacie i zaciskając spód.",
        "**Appretto.** Po wyjęciu z lodówki kulki garują 3–4 h w temperaturze pokojowej w zamkniętej skrzynce, bez otwierania. **Nigdy nie rozciągaj zimnego ciasta.**",
    ]),
    GuideSection(title: "Stesura bez wałka", items: [
        "Wyjmij kulkę szpachelką pod kątem, bez deformowania.",
        "Podsypuj wyłącznie **semolą di grano duro rimacinata**; zwykła mąka 00 przypala się w piecu i daje gorzki posmak.",
        "Opuszkami palców wypychaj gaz **ze środka na zewnątrz**, zostawiając nietknięty brzeg 1,5–2 cm.",
        "Tak powstaje puszysty, napowietrzony rant canotto.",
    ]),
]

func markdown(_ s: String) -> AttributedString {
    (try? AttributedString(markdown: s, options: .init(interpretedSyntax: .inlineOnlyPreservingWhitespace)))
        ?? AttributedString(s)
}

struct GuideView: View {
    var body: some View {
        ScrollView {
            Hero(title: "Kompendium Caputo Nuvola", subtitle: "Tipo 0 · W 270–290 · P/L 0,50–0,60 · białko 12,5 %")
            VStack(alignment: .leading, spacing: 26) {
                Text(markdown(guideIntro))
                    .font(.title3)
                    .padding(24)
                    .glassEffect(.regular, in: .rect(cornerRadius: 26))
                    .padding(.top, -48)
                ForEach(guideSections) { section in
                    VStack(alignment: .leading, spacing: 10) {
                        Text(section.title).font(.title2.weight(.semibold))
                        if let intro = section.intro {
                            Text(markdown(intro))
                        }
                        ForEach(Array(section.items.enumerated()), id: \.offset) { i, item in
                            HStack(alignment: .firstTextBaseline, spacing: 10) {
                                Text(section.numbered ? "\(i + 1)." : "•")
                                    .monospacedDigit()
                                    .foregroundStyle(.secondary)
                                    .frame(width: 16, alignment: .trailing)
                                Text(markdown(item))
                            }
                        }
                    }
                }
            }
            .lineSpacing(3)
            .fixedSize(horizontal: false, vertical: true)
            .textSelection(.enabled)
            .padding(.horizontal, 32)
            .padding(.bottom, 32)
            .frame(maxWidth: 760, alignment: .leading)
        }
        .ignoresSafeArea(edges: .top)
    }
}
