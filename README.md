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

---

## 🔬 Matematyczny Model Fermentacji & Specyfika Caputo Nuvola

### 1. Dlaczego Caputo Nuvola (W 270–290, P/L 0.50–0.60)?
- **Odmiana**: Mąka pszenna miękka Tipo "0" z 12.5% zawartością białka, opracowana we współpracy z mistrzem Vincenzo Capuano.
- **Cornicione a Canotto**: Posiada unikalne właściwości pęcznienia skrobi i akumulacji dwutlenku węgla w strukturze pęcherzykowej rantu.
- **Optymalna hydratacja**: **68% – 72%** (domyślnie 70%).
- **Okno dojrzałości**: 18 do 36 godzin (maksymalnie 48 godzin w lodówce 4°C). Przetrzymywanie mąki o W ~280 powyżej 48h prowadzi do nadmiernej proteolizy (rozkładu wiązań glutenowych przez enzymy), co grozi opadnięciem rantu i rwaniem się ciasta przy stesurze.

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
3. **Puntata & Maturazione**:
   - 1–2h w bloku w temperaturze pokojowej, następnie zamknięty pojemnik do chłodni (4°C) na czas CT.
4. **Staglio & Appretto**:
   - Dzielenie szpachelką na porcje (zalecane **270g** dla stylu canotto).
   - Naciąganie kulki ruchem obrotowym (*pirlatura*) i szczelne zamknięcie spodu.
   - **Kluczowe**: Garowanie kulek w temperaturze pokojowej przez min. **3–4 godziny** przed pieczeniem. Ciasto musi osiągnąć 18–20°C, aby gluten się zrelaksował, a pęcherze gazu mogły rosnąć.
5. **Stesura na Semoli Rimacinata**:
   - Zakaz wałka! Rozciągaj opuszkami palców, delikatnie wypychając gaz ze środka do brzegu (pozostawiając 1.5–2 cm nietykalnego rantu).
   - Używaj wyłącznie semoli di grano duro rimacinata – nie pali się w wysokich temperaturach pieca (450°C+).

---

## 🧪 Testy Jednostkowe

Pakiet zawiera automatyczne testy jednostkowe sprawdzające zachowanie masy w procentach piekarskich, krzywą drożdży i regułę temperatur:
```bash
python3 /home/kszunio/pizza_calculator/test_calculator.py
```
