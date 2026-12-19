# 🍕 Neapolitan Pizza Dough Calculator (Caputo Nuvola & Świeże Drożdże)

Profesjonalny kalkulator z interfejsem graficznym (GUI) do precyzyjnego wyliczania składników, bilansu temperatur i harmonogramu fermentacji ciasta na pizzę neapolitańską w nowoczesnym stylu (*Pizza Contemporanea / Canotto*).

Skalibrowany laboratoryjnie pod mąkę **Caputo Nuvola Tipo "0"** (W 270–290, P/L 0.50–0.60) oraz **wyłącznie świeże drożdże piekarskie** (*Lievito di birra fresco*).

---

## 🚀 Szybkie Uruchomienie

Aplikację można uruchomić na kilka sposobów:

1. **Z poziomu terminala (dowolny katalog):**
   ```bash
   pizza-calc
   ```
2. **Bezpośrednio przez Pythona:**
   ```bash
   python3 /home/kszunio/pizza_calculator/main.py
   # lub jako moduł:
   PYTHONPATH=/home/kszunio python3 -m pizza_calculator
   ```
3. **Z menu programów systemu (GNOME / KDE / Bazzite):**
   - Szukaj: `Kalkulator Pizzy Neapolitańskiej`

### 🪟 Windows (instalator .exe)

Gotowy instalator leży w repozytorium: **[`installer/PizzaCalculator-Setup-1.0.0.exe`](installer/PizzaCalculator-Setup-1.0.0.exe)** – wystarczy go skopiować na Windowsa 10/11 (x64) i uruchomić.

Instalator `PizzaCalculator-Setup-<wersja>.exe` (PyInstaller + Inno Setup, bez uprawnień administratora, skrót w menu Start i opcjonalnie na pulpicie) buduje się:

- **automatycznie na GitHubie** – workflow `.github/workflows/windows-installer.yml` (ręcznie z zakładki *Actions* albo po wypchnięciu taga `v*`; plik `.exe` trafia do artefaktów / release),
- **lokalnie na Linuksie (Wine w kontenerze podman)** – nic nie jest instalowane w systemie; pierwsze uruchomienie przygotowuje Wine + Pythona + Inno Setup w `~/.cache/pizza-calc-wine` (kilka minut), kolejne trwają ok. minuty:
  ```bash
  packaging/windows/build_with_wine.sh
  ```
  Wynik: `installer/PizzaCalculator-Setup-<wersja>.exe`.
- **lokalnie na Windowsie** – wymaga Pythona 3.11+ i Inno Setup 6 (`winget install JRSoftware.InnoSetup`):
  ```powershell
  powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1
  ```

### 🍎 macOS (natywna aplikacja SwiftUI)

W katalogu [`macos/`](macos/) jest natywna wersja na macOS 26+ w SwiftUI z interfejsem Liquid Glass. Liczy dokładnie to samo co `model.py` (port 1:1), a interfejs jest przeprojektowany pod kuchnię:

- **Receptura** – lista do ważenia z odhaczaniem składników, woda od razu rozbita na 80% na start i 20% „a filo”.
- **Harmonogram** – oś czasu z dniami i godzinami, znacznikiem „Teraz” i eksportem kroków do Kalendarza (z przypomnieniami).
- **Termin pieczenia** – wybór dnia („Dziś / Jutro / Pojutrze…”) i godziny co 30 min; gdy nie zdążysz, aplikacja proponuje najwcześniejszy możliwy termin.
- Systemowy jasny/ciemny motyw, polskie menu ze skrótami (⌘1–3 widoki, ⇧⌘C kopiuj recepturę, ⌘E do Kalendarza), zapamiętywanie ustawień.

Wymaga Xcode 26+ (Swift 6.2). Budowanie `Kalkulator Pizzy.app` (wynik w `macos/build/`):
```bash
cd macos && scripts/build-app.sh
```
Testy (w tym porównanie z modelem Pythona na 308 losowych zestawach parametrów):
```bash
cd macos && swift test
```
Po zmianie `model.py` odśwież dane porównawcze: `python3 scripts/make_fixtures.py` (z katalogu `macos/`).

---

## 🔬 Matematyczny Model Fermentacji & Specyfika Caputo Nuvola

### 1. Dlaczego Caputo Nuvola (W 270–290, P/L 0.50–0.60)?
- **Odmiana**: Mąka pszenna miękka Tipo "0" z 12.5% zawartością białka, opracowana we współpracy z mistrzem Vincenzo Capuano.
- **Cornicione a Canotto**: Posiada unikalne właściwości pęcznienia skrobi i akumulacji dwutlenku węgla w strukturze pęcherzykowej rantu.
- **Hydratacja**: przepisy na Nuvoli mieszczą się zwykle w ok. **63% – 75%**, najczęściej ok. 70% (domyślnie 70%). Producent nie podaje zakresu.
- **Czas dojrzewania**: według [Mulino Caputo](https://www.mulinocaputo.it/prodotti/nuvola/) Nuvola nadaje się do długich odpoczynków; dla klasycznego ciasta idealnie ok. **72 h** (ok. 48 h w lodówce + ok. 24 h w ~22°C). Kalkulator ostrzega powyżej 48 h w lodówce lub 72 h łącznie – dłużej grozi nadmierna proteoliza (rozkład glutenu przez enzymy), ciasto słabnie i rwie się przy stesurze.

### 2. Wyłącznie Świeże Drożdże (Lievito di Birra Fresco)
- Brak martwych komórek drożdżowych (glutationu obecnego w drożdżach suchych), dzięki czemu siatka glutenowa pozostaje zwarta.
- Czysty, szlachetny profil aromatyczny pozbawiony ciężkiego drożdżowego posmaku.
- **Model matematyczny**: Oparty na ekstrapolacji empirycznej macierzy TXCraig1 (PizzaMaking forum) z równaniem Arrheniusa dla kinetyki $Saccharomyces\ cerevisiae$:
  $$Y\% = 2.5523 \times (t_{\text{eff}})^{-1.198} \times e^{-0.122 \times (T_{\text{RT}} - 20)}$$
  gdzie godziny w lodówce ($t_{\text{CT}}$) przeliczane są na efektywne godziny RT z uwzględnieniem drastycznego spowolnienia metabolizmu komórkowego w 4°C (aktywność gazotwórcza na poziomie ~8-10% przy zachowaniu ~35% aktywności enzymów proteolitycznych i amylolitycznych).

### 3. Bilans Temperatur Wody (Reguła 55 / T_water)
Temperatura ciasta po wyjściu z miksera (*temperatura di chiusura*) powinna wynosić ściśle **23.0°C – 24.0°C**. Kalkulator automatycznie wylicza temperaturę wody z uwzględnieniem tarcia wybranego urządzenia:
$$T_{\text{water}} = (3 \times T_{\text{target\_dough}}) - (T_{\text{room}} + T_{\text{flour}} + T_{\text{friction}})$$
Dla mikserów planetarnych generujących 7–8°C tarcia, kalkulator zaleca użycie **wody z lodówki o temp. 4–8°C**.

---

## 🧑‍🍳 Standard "Restaurant Grade" – Krok po Kroku

1. **Metoda "A Filo" (80/20)**:
   - Wlej 80% zimnej wody z rozpuszczonymi drożdżami i wsyp całą mąkę.
   - Wyrabiaj na niskich obrotach do wchłonięcia płynu.
   - Dodaj sól (wzmacnia i ściąga siatkę glutenową).
   - Stopniowo, cienkim strumieniem (*a filo*) dolewaj pozostałe 20% wody, pozwalając ciastu odklejać się od misy.
2. **Pieghe di Rinforzo (Składania)**:
   - 2–3 serie złożeń *coil fold* lub *slap & fold* w odstępach 15 minut na lekko naoliwionym blacie.
3. **Puntata**:
   - Zwykle 1–2 h w bloku w temperaturze pokojowej (składania wykonuje się na jej początku).
4. **Staglio – przed lodówką**:
   - Pod koniec puntaty dzielenie szpachelką na porcje (zalecane **270g** dla stylu canotto).
   - Naciąganie kulki ruchem obrotowym (*pirlatura*) i szczelne zamknięcie spodu.
   - Kulki w zamkniętych pojemnikach / skrzynce do lodówki (4°C) na czas CT. Zimnego bloku prosto z lodówki nie dzielimy – jest sztywny, a świeże kulki potrzebowałyby potem 5–6 h na rozluźnienie.
5. **Appretto**:
   - **Kluczowe**: Kulki po wyjęciu z lodówki garują w temperaturze pokojowej przez **3–4 godziny** przed pieczeniem, bez otwierania pojemnika. Ciasto musi osiągnąć 18–20°C, aby gluten się zrelaksował, a pęcherze gazu mogły rosnąć.
   - Przy fermentacji bez lodówki (styl AVPN): puntata, staglio, a potem appretto w skrzynkach w temperaturze pokojowej.
6. **Stesura na Semoli Rimacinata**:
   - Zakaz wałka! Rozciągaj opuszkami palców, delikatnie wypychając gaz ze środka do brzegu (pozostawiając 1.5–2 cm nietykalnego rantu).
   - Używaj wyłącznie semoli di grano duro rimacinata – nie pali się w wysokich temperaturach pieca (450°C+).

---

## 🧪 Testy Jednostkowe

Pakiet zawiera automatyczne testy jednostkowe sprawdzające zachowanie masy w procentach piekarskich, krzywą drożdży i regułę temperatur:
```bash
python3 /home/kszunio/pizza_calculator/test_calculator.py
```
