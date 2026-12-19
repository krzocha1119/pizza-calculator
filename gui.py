"""Graphical User Interface for Neapolitan Pizza Dough Calculator.

Built with PySide6 (Qt6), featuring a dark Italian artisan pizzeria aesthetic,
live ingredient calculation, dynamic baking schedule, and an in-depth Caputo Nuvola masterclass.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pizza_calculator.model import (
    KNEAD_METHOD_LABELS,
    PizzaCalculationInput,
    PizzaCalculationResult,
    calculate_pizza_recipe,
)

DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #15181E;
    color: #E2E8F0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 13px;
}

/* Labels & checkboxes must not paint their own dark box on top of cards */
QLabel, QCheckBox {
    background: transparent;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #4A5568;
    border-radius: 3px;
    background-color: #0F1217;
}
QCheckBox::indicator:hover {
    border-color: #ED8936;
}
QCheckBox::indicator:checked {
    background-color: #ED8936;
    border-color: #FBD38D;
}

QScrollArea {
    border: none;
}

/* Group Boxes / Cards */
QGroupBox {
    background-color: #1E232D;
    border: 1px solid #2D3748;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 14px;
    font-weight: bold;
    color: #F8FAFC;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 8px;
    background-color: #2D3748;
    color: #F6AD55;
    border-radius: 4px;
    left: 12px;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #2D3748;
    background-color: #1A1F29;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background: #1E232D;
    color: #A0AEC0;
    padding: 10px 16px;
    border: 1px solid #2D3748;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background: #2D3748;
    color: #FBD38D;
    border-bottom: 2px solid #ED8936;
}
QTabBar::tab:hover:!selected {
    background: #28303E;
    color: #E2E8F0;
}

/* Inputs & SpinBoxes */
QSpinBox, QDoubleSpinBox, QComboBox, QTimeEdit, QDateTimeEdit {
    background-color: #0F1217;
    border: 1px solid #3F4D63;
    border-radius: 5px;
    padding: 5px 8px;
    color: #F7FAFC;
    font-size: 13px;
    selection-background-color: #DD6B20;
}
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QTimeEdit:focus, QDateTimeEdit:focus {
    border: 1px solid #ED8936;
}
QSpinBox:disabled, QDoubleSpinBox:disabled {
    color: #4A5568;
    border-color: #2D3748;
}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {
    width: 18px;
    background-color: #1E232D;
    border-left: 1px solid #3F4D63;
}
QAbstractSpinBox::up-button {
    border-top-right-radius: 5px;
}
QAbstractSpinBox::down-button {
    border-bottom-right-radius: 5px;
}
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {
    background-color: #3A475C;
}
QAbstractSpinBox::up-arrow {
    image: url("@ICONS@/arrow-up.svg");
    width: 10px;
    height: 6px;
}
QAbstractSpinBox::down-arrow, QComboBox::down-arrow, QDateTimeEdit::down-arrow {
    image: url("@ICONS@/arrow-down.svg");
    width: 10px;
    height: 6px;
}
QAbstractSpinBox::up-arrow:disabled, QAbstractSpinBox::down-arrow:disabled {
    image: none;
}
QComboBox::drop-down, QDateTimeEdit::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background-color: #1E232D;
    border: 1px solid #3F4D63;
    selection-background-color: #C05621;
    color: #F7FAFC;
}

/* Sliders */
QSlider::groove:horizontal {
    border: 1px solid #2D3748;
    height: 6px;
    background: #0F1217;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #C05621, stop:1 #ED8936);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #FBD38D;
    border: 1px solid #DD6B20;
    width: 16px;
    margin-top: -5px;
    margin-bottom: -5px;
    border-radius: 8px;
}
QSlider::handle:horizontal:hover {
    background: #FFFFFF;
}

/* Buttons */
QPushButton {
    background-color: #2D3748;
    color: #F7FAFC;
    border: 1px solid #4A5568;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #3A475C;
    border-color: #ED8936;
}
QPushButton:pressed {
    background-color: #C05621;
}

QPushButton.primary {
    background-color: #C05621;
    border: 1px solid #DD6B20;
    color: #FFFFFF;
}
QPushButton.primary:hover {
    background-color: #DD6B20;
}

QPushButton.preset {
    background-color: #1A202C;
    border: 1px solid #2D3748;
    padding: 5px 6px;
    font-size: 12px;
    min-height: 18px;
}
QPushButton.preset:hover {
    border-color: #ED8936;
    color: #FBD38D;
}

/* ScrollBars */
QScrollBar:vertical {
    background: #15181E;
    width: 10px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #2D3748;
    min-height: 20px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #4A5568;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Text Display */
QTextEdit {
    background-color: #12151B;
    border: 1px solid #2D3748;
    border-radius: 6px;
    color: #E2E8F0;
    padding: 10px;
    line-height: 1.5;
}
"""

ICONS_DIR = Path(__file__).resolve().parent / "icons"
DARK_STYLESHEET = DARK_STYLESHEET.replace("@ICONS@", ICONS_DIR.as_posix())


class IngredientCard(QFrame):
    """Modern card displaying an ingredient amount and percentage."""

    def __init__(
        self,
        title: str,
        icon: str,
        amount_text: str = "0 g",
        detail_text: str = "",
        accent_color: str = "#ED8936",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setStyleSheet(
            f"""
            IngredientCard {{
                background-color: #1A1F29;
                border: 1px solid #2D3748;
                border-left: 4px solid {accent_color};
                border-radius: 6px;
                padding: 6px;
            }}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)

        header_layout = QHBoxLayout()
        self.icon_label = QLabel(icon)
        self.icon_label.setStyleSheet("font-size: 18px;")
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            "font-size: 12px; color: #A0AEC0; font-weight: 600; text-transform: uppercase;"
        )
        header_layout.addWidget(self.icon_label)
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()

        self.amount_label = QLabel(amount_text)
        self._set_amount_color(accent_color)

        self.detail_label = QLabel(detail_text)
        self.detail_label.setWordWrap(True)
        self.detail_label.setStyleSheet("font-size: 11px; color: #A0AEC0;")

        layout.addLayout(header_layout)
        layout.addWidget(self.amount_label)
        layout.addWidget(self.detail_label)
        layout.addStretch()

    def _set_amount_color(self, color: str) -> None:
        self.amount_label.setStyleSheet(
            f"font-size: 22px; font-weight: 800; color: {color}; margin-top: 2px;"
        )

    def update_values(self, amount: str, detail: str, color: str | None = None) -> None:
        self.amount_label.setText(amount)
        self.detail_label.setText(detail)
        if color:
            self._set_amount_color(color)


class PizzaCalculatorWindow(QMainWindow):
    """Main window for Neapolitan Pizza Dough Calculator."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(
            "Kalkulator Ciasta do Pizzy Neapolitańskiej – Caputo Nuvola"
        )
        icon_path = Path(__file__).resolve().parent / "pizza-icon.svg"
        self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1280, 860)
        self.setMinimumSize(1000, 640)
        self.setStyleSheet(DARK_STYLESHEET)

        self.last_result: PizzaCalculationResult | None = None
        self._init_ui()
        # Create the status bar up front so the first "copied" message
        # does not make the whole layout jump.
        self.statusBar().setStyleSheet("color: #68D391;")
        self.calculate()

    @staticmethod
    def _slider_spin(spin: QAbstractSpinBox, width: int = 96) -> None:
        """Spin box paired with a slider: wide enough for the value, no arrows."""
        spin.setMinimumWidth(width)
        spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        spin.setAlignment(Qt.AlignmentFlag.AlignRight)

    def _init_ui(self) -> None:
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(14)

        # Left Column: Inputs. Wrapped in a scroll area that only shows a
        # scrollbar when the window is too short, so widgets are never squashed.
        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 4, 0)
        left_layout.setSpacing(8)
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_scroll.setFrameShape(QFrame.Shape.NoFrame)
        left_scroll.setWidget(left_container)

        # Title Banner
        banner = QFrame()
        banner.setStyleSheet(
            """
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7B341E, stop:1 #C05621);
                border-radius: 8px;
            }
            """
        )
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(16, 12, 16, 12)
        banner_layout.setSpacing(4)
        banner_title = QLabel("PIZZA NAPOLETANA CONTEMPORANEA")
        banner_title.setStyleSheet(
            "font-size: 14px; font-weight: 900; color: #FFF; letter-spacing: 1px;"
        )
        banner_sub = QLabel("Farina Caputo Nuvola (Tipo 0) • Świeże Drożdże")
        banner_sub.setStyleSheet("font-size: 11px; color: #FEEBC8; font-weight: 500;")
        banner_layout.addWidget(banner_title)
        banner_layout.addWidget(banner_sub)
        left_layout.addWidget(banner)

        # Group 1: Basic Parameters
        group_basic = QGroupBox("1. Podstawowe Parametry (Ilość i Czasy)")
        basic_layout = QVBoxLayout(group_basic)
        basic_layout.setSpacing(8)

        # Number of balls
        basic_layout.addWidget(QLabel("Liczba placków (kulek):"))
        ball_count_layout = QHBoxLayout()
        self.spin_balls = QSpinBox()
        self.spin_balls.setRange(1, 40)
        self.spin_balls.setValue(4)
        self.spin_balls.setSuffix(" szt.")
        self._slider_spin(self.spin_balls)
        self.slider_balls = QSlider(Qt.Orientation.Horizontal)
        self.slider_balls.setRange(1, 40)
        self.slider_balls.setValue(4)
        ball_count_layout.addWidget(self.slider_balls)
        ball_count_layout.addWidget(self.spin_balls)
        basic_layout.addLayout(ball_count_layout)

        # Ball Weight
        basic_layout.addWidget(QLabel("Waga jednej kulki ciasta (panetto):"))
        ball_weight_layout = QHBoxLayout()
        self.spin_weight = QSpinBox()
        self.spin_weight.setRange(180, 360)
        self.spin_weight.setValue(270)
        self.spin_weight.setSuffix(" g")
        self._slider_spin(self.spin_weight)
        self.slider_weight = QSlider(Qt.Orientation.Horizontal)
        self.slider_weight.setRange(180, 360)
        self.slider_weight.setValue(270)
        ball_weight_layout.addWidget(self.slider_weight)
        ball_weight_layout.addWidget(self.spin_weight)
        basic_layout.addLayout(ball_weight_layout)

        # Preset weight buttons
        preset_layout = QHBoxLayout()
        btn_250 = QPushButton("Klasyczna 250g")
        btn_250.setProperty("class", "preset")
        btn_250.clicked.connect(lambda: self.spin_weight.setValue(250))
        btn_270 = QPushButton("Canotto 270g ⭐")
        btn_270.setProperty("class", "preset")
        btn_270.clicked.connect(lambda: self.spin_weight.setValue(270))
        btn_300 = QPushButton("Maxi 300g")
        btn_300.setProperty("class", "preset")
        btn_300.clicked.connect(lambda: self.spin_weight.setValue(300))
        preset_layout.addWidget(btn_250)
        preset_layout.addWidget(btn_270)
        preset_layout.addWidget(btn_300)
        basic_layout.addLayout(preset_layout)

        # Time Room Temp (RT)
        basic_layout.addWidget(
            QLabel("Czas w temperaturze pokojowej (RT: puntata + appretto):")
        )
        rt_layout = QHBoxLayout()
        self.spin_rt = QDoubleSpinBox()
        self.spin_rt.setRange(0.5, 48.0)
        self.spin_rt.setDecimals(1)
        self.spin_rt.setSingleStep(0.5)
        self.spin_rt.setValue(4.0)
        self.spin_rt.setSuffix(" h")
        self._slider_spin(self.spin_rt)
        self.slider_rt = QSlider(Qt.Orientation.Horizontal)
        self.slider_rt.setRange(1, 96)  # * 0.5
        self.slider_rt.setValue(8)
        rt_layout.addWidget(self.slider_rt)
        rt_layout.addWidget(self.spin_rt)
        basic_layout.addLayout(rt_layout)

        # Time Cold Temp (CT)
        basic_layout.addWidget(QLabel("Czas dojrzewania w lodówce (CT):"))
        ct_layout = QHBoxLayout()
        self.spin_ct = QDoubleSpinBox()
        self.spin_ct.setRange(0.0, 96.0)
        self.spin_ct.setDecimals(0)
        self.spin_ct.setSingleStep(1.0)
        self.spin_ct.setValue(20.0)
        self.spin_ct.setSuffix(" h")
        self._slider_spin(self.spin_ct)
        self.slider_ct = QSlider(Qt.Orientation.Horizontal)
        self.slider_ct.setRange(0, 96)
        self.slider_ct.setValue(20)
        ct_layout.addWidget(self.slider_ct)
        ct_layout.addWidget(self.spin_ct)
        basic_layout.addLayout(ct_layout)

        # Quick schedule preset buttons
        sched_btn_layout = QHBoxLayout()
        btn_direct_8h = QPushButton("Tylko RT (8h)")
        btn_direct_8h.setProperty("class", "preset")
        btn_direct_8h.clicked.connect(lambda: self._set_times(8.0, 0.0))
        btn_cold_24h = QPushButton("Klasyk (4h RT + 20h CT) ⭐")
        btn_cold_24h.setProperty("class", "preset")
        btn_cold_24h.clicked.connect(lambda: self._set_times(4.0, 20.0))
        btn_cold_48h = QPushButton("Długie CT (4h RT + 44h CT)")
        btn_cold_48h.setProperty("class", "preset")
        btn_cold_48h.clicked.connect(lambda: self._set_times(4.0, 44.0))
        sched_btn_layout.addWidget(btn_direct_8h)
        sched_btn_layout.addWidget(btn_cold_24h)
        sched_btn_layout.addWidget(btn_cold_48h)
        basic_layout.addLayout(sched_btn_layout)

        left_layout.addWidget(group_basic)

        # Group 2: Fine-Tuning & Flour Specs
        # "&&" – a single "&" is treated by Qt as a keyboard-shortcut marker
        group_advanced = QGroupBox("2. Receptura && Warunki Otoczenia")
        adv_layout = QGridLayout(group_advanced)
        adv_layout.setSpacing(8)
        adv_layout.setColumnStretch(2, 1)

        # Hydration
        adv_layout.addWidget(QLabel("Hydratacja:"), 0, 0)
        self.spin_hydration = QDoubleSpinBox()
        self.spin_hydration.setRange(58.0, 80.0)
        self.spin_hydration.setDecimals(1)
        self.spin_hydration.setMinimumWidth(110)
        self.spin_hydration.setSingleStep(0.5)
        self.spin_hydration.setValue(70.0)
        self.spin_hydration.setSuffix(" %")
        adv_layout.addWidget(self.spin_hydration, 0, 1)

        hydr_hint = QLabel("(przepisy na Nuvoli: zwykle 63-75%)")
        hydr_hint.setStyleSheet("font-size: 11px; color: #A0AEC0;")
        adv_layout.addWidget(hydr_hint, 0, 2)

        # Salt
        adv_layout.addWidget(QLabel("Sól morska:"), 1, 0)
        self.spin_salt = QDoubleSpinBox()
        self.spin_salt.setRange(1.8, 3.5)
        self.spin_salt.setDecimals(1)
        self.spin_salt.setSingleStep(0.1)
        self.spin_salt.setValue(2.8)
        self.spin_salt.setSuffix(" %")
        adv_layout.addWidget(self.spin_salt, 1, 1)

        salt_hint = QLabel("(standard AVPN: 2.8% - 3.0%)")
        salt_hint.setStyleSheet("font-size: 11px; color: #A0AEC0;")
        adv_layout.addWidget(salt_hint, 1, 2)

        # Temperatures
        adv_layout.addWidget(QLabel("Temp. pokojowa:"), 2, 0)
        self.spin_temp_rt = QDoubleSpinBox()
        self.spin_temp_rt.setRange(15.0, 32.0)
        self.spin_temp_rt.setDecimals(1)
        self.spin_temp_rt.setSingleStep(0.5)
        self.spin_temp_rt.setValue(21.0)
        self.spin_temp_rt.setSuffix(" °C")
        adv_layout.addWidget(self.spin_temp_rt, 2, 1)

        adv_layout.addWidget(QLabel("Temp. lodówki:"), 3, 0)
        self.spin_temp_ct = QDoubleSpinBox()
        self.spin_temp_ct.setRange(2.0, 8.0)
        self.spin_temp_ct.setDecimals(1)
        self.spin_temp_ct.setSingleStep(0.5)
        self.spin_temp_ct.setValue(4.0)
        self.spin_temp_ct.setSuffix(" °C")
        adv_layout.addWidget(self.spin_temp_ct, 3, 1)

        # Knead method
        adv_layout.addWidget(QLabel("Metoda wyrabiania:"), 4, 0)
        self.combo_knead = QComboBox()
        for k, v in KNEAD_METHOD_LABELS.items():
            self.combo_knead.addItem(v, k)
        self.combo_knead.setCurrentIndex(2)  # Mikser planetarny
        adv_layout.addWidget(self.combo_knead, 4, 1, 1, 2)

        # Olive oil toggle (Home oven feature)
        self.check_oil = QCheckBox("Dodaj oliwę (do piekarnika domowego)")
        self.check_oil.setStyleSheet("color: #CBD5E0;")
        self.spin_oil = QDoubleSpinBox()
        self.spin_oil.setRange(0.0, 3.0)
        self.spin_oil.setDecimals(1)
        self.spin_oil.setMaximumWidth(140)
        self.spin_oil.setSingleStep(0.5)
        self.spin_oil.setValue(1.5)
        self.spin_oil.setSuffix(" %")
        self.spin_oil.setEnabled(False)
        self.check_oil.toggled.connect(self.spin_oil.setEnabled)

        adv_layout.addWidget(self.check_oil, 5, 0, 1, 2)
        adv_layout.addWidget(self.spin_oil, 5, 2)

        left_layout.addWidget(group_advanced)

        # Group 3: Target Bake Time for Timeline
        group_time = QGroupBox("3. Planowana Data i Godzina Pieczenia")
        time_layout = QHBoxLayout(group_time)
        self.dt_bake = QDateTimeEdit()
        self.dt_bake.setCalendarPopup(True)
        self.dt_bake.setDisplayFormat("yyyy-MM-dd HH:mm")
        # Default: the nearest 19:00 that still leaves time for the default
        # 4h RT + 20h CT schedule (otherwise the plan would start in the past).
        now = datetime.now()
        init_time = now.replace(hour=19, minute=0, second=0, microsecond=0)
        while init_time - timedelta(hours=4.0 + 20.0 + 1.0) < now:
            init_time += timedelta(days=1)
        self.dt_bake.setDateTime(init_time)
        time_layout.addWidget(self.dt_bake)

        left_layout.addWidget(group_time)
        left_layout.addStretch()

        # Right Column: Results & Knowledge Base (Tabs)
        self.tabs = QTabWidget()

        # Tab 1: Recipe & Ingredients
        tab_recipe = QWidget()
        tab_recipe_layout = QVBoxLayout(tab_recipe)
        tab_recipe_layout.setContentsMargins(14, 14, 14, 14)
        tab_recipe_layout.setSpacing(10)

        # Ingredient Cards Grid
        grid_ingredients = QGridLayout()
        grid_ingredients.setSpacing(10)

        self.card_flour = IngredientCard(
            "Mąka Caputo Nuvola", "🌾", "0 g", "Tipo 0 • W 270-290", "#ED8936"
        )
        self.card_water = IngredientCard(
            "Woda", "💧", "0 g", "70.0% hydratacji", "#3182CE"
        )
        self.card_yeast = IngredientCard(
            "Świeże Drożdże", "🧫", "0.00 g", "Lievito fresco", "#48BB78"
        )
        self.card_salt = IngredientCard(
            "Sól Morska", "🧂", "0 g", "2.8% mąki", "#E2E8F0"
        )
        self.card_water_temp = IngredientCard(
            "Temp. Wody do Wyrobienia",
            "🌡️",
            "0 °C",
            "Dla ciasta końcowego 23-24°C",
            "#ECC94B",
        )
        self.card_total = IngredientCard(
            "Łączna Masa Ciasta", "⚖️", "0 g", "4 kulki po 270 g", "#9F7AEA"
        )

        grid_ingredients.addWidget(self.card_flour, 0, 0)
        grid_ingredients.addWidget(self.card_water, 0, 1)
        grid_ingredients.addWidget(self.card_yeast, 1, 0)
        grid_ingredients.addWidget(self.card_salt, 1, 1)
        grid_ingredients.addWidget(self.card_water_temp, 2, 0)
        grid_ingredients.addWidget(self.card_total, 2, 1)

        tab_recipe_layout.addLayout(grid_ingredients)

        # Status & Advisory Box
        self.alert_box = QTextEdit()
        self.alert_box.setReadOnly(True)
        self.alert_box.setMinimumHeight(110)
        self.alert_box.setStyleSheet(
            """
            QTextEdit {
                background-color: #1A1F29;
                border: 1px solid #3F4D63;
                border-radius: 6px;
                color: #CBD5E0;
                font-size: 12px;
            }
            """
        )
        alert_header = QLabel("Wskazówki technologiczne i alerty:")
        alert_header.setStyleSheet("font-weight: 700; color: #FBD38D;")
        tab_recipe_layout.addWidget(alert_header)
        tab_recipe_layout.addWidget(self.alert_box, stretch=1)

        # Recipe action buttons
        btn_box = QHBoxLayout()
        self.btn_copy_recipe = QPushButton("📋 Kopiuj Pełny Przepis do Schowka")
        self.btn_copy_recipe.setProperty("class", "primary")
        self.btn_copy_recipe.clicked.connect(self.copy_recipe_to_clipboard)

        self.btn_recalc = QPushButton("🔄 Przelicz Ponownie")
        self.btn_recalc.clicked.connect(self.calculate)

        btn_box.addWidget(self.btn_copy_recipe)
        btn_box.addWidget(self.btn_recalc)
        tab_recipe_layout.addLayout(btn_box)

        self.tabs.addTab(tab_recipe, "🍕 Receptura")

        # Tab 2: Dynamic Schedule Timeline
        tab_sched = QWidget()
        tab_sched_layout = QVBoxLayout(tab_sched)
        tab_sched_layout.setContentsMargins(14, 14, 14, 14)

        sched_header = QLabel(
            "Precyzyjny Harmonogram Krok Po Kroku (Restaurant Grade Execution):"
        )
        sched_header.setStyleSheet("font-weight: 700; color: #FBD38D; font-size: 13px;")
        tab_sched_layout.addWidget(sched_header)

        self.sched_text = QTextEdit()
        self.sched_text.setReadOnly(True)
        self.sched_text.setStyleSheet(
            """
            QTextEdit {
                background-color: #12151B;
                border: 1px solid #2D3748;
                border-radius: 6px;
                color: #E2E8F0;
                font-family: "Cascadia Mono", Consolas, "DejaVu Sans Mono", "Courier New", monospace;
                font-size: 12px;
                padding: 12px;
            }
            """
        )
        tab_sched_layout.addWidget(self.sched_text)

        btn_copy_sched = QPushButton("📋 Kopiuj Harmonogram do Schowka")
        btn_copy_sched.clicked.connect(self.copy_schedule_to_clipboard)
        tab_sched_layout.addWidget(btn_copy_sched)

        self.tabs.addTab(tab_sched, "⏱️ Harmonogram")

        # Tab 3: Caputo Nuvola Masterclass Guide
        tab_guide = QWidget()
        tab_guide_layout = QVBoxLayout(tab_guide)
        tab_guide_layout.setContentsMargins(14, 14, 14, 14)

        self.guide_text = QTextEdit()
        self.guide_text.setReadOnly(True)
        self.guide_text.setStyleSheet(
            """
            QTextEdit {
                background-color: #12151B;
                border: 1px solid #2D3748;
                border-radius: 6px;
                color: #E2E8F0;
                font-size: 13px;
                line-height: 1.6;
                padding: 14px;
            }
            """
        )
        self._populate_masterclass_guide()
        tab_guide_layout.addWidget(self.guide_text)

        self.tabs.addTab(tab_guide, "🎓 Kompendium Nuvola")
        self.tabs.setTabToolTip(0, "Receptura i składniki")
        self.tabs.setTabToolTip(1, "Harmonogram pieczenia krok po kroku")
        self.tabs.setTabToolTip(2, "Kompendium wiedzy o mące Caputo Nuvola")

        # Layout Assembly
        left_scroll.setMinimumWidth(left_container.minimumSizeHint().width() + 14)
        main_layout.addWidget(left_scroll, stretch=1)
        main_layout.addWidget(self.tabs, stretch=1)

        # Wire Up Signals for Instant Live Calculation
        self.slider_balls.valueChanged.connect(self.spin_balls.setValue)
        self.spin_balls.valueChanged.connect(self.slider_balls.setValue)
        self.spin_balls.valueChanged.connect(self.calculate)

        self.slider_weight.valueChanged.connect(self.spin_weight.setValue)
        self.spin_weight.valueChanged.connect(self.slider_weight.setValue)
        self.spin_weight.valueChanged.connect(self.calculate)

        self.slider_rt.valueChanged.connect(
            lambda v: self.spin_rt.setValue(round(v * 0.5, 1))
        )
        self.spin_rt.valueChanged.connect(lambda v: self.slider_rt.setValue(int(v * 2)))
        self.spin_rt.valueChanged.connect(self.calculate)

        self.slider_ct.valueChanged.connect(lambda v: self.spin_ct.setValue(float(v)))
        self.spin_ct.valueChanged.connect(lambda v: self.slider_ct.setValue(int(v)))
        self.spin_ct.valueChanged.connect(self.calculate)

        self.spin_hydration.valueChanged.connect(self.calculate)
        self.spin_salt.valueChanged.connect(self.calculate)
        self.spin_temp_rt.valueChanged.connect(self.calculate)
        self.spin_temp_ct.valueChanged.connect(self.calculate)
        self.combo_knead.currentIndexChanged.connect(self.calculate)
        self.check_oil.toggled.connect(self.calculate)
        self.spin_oil.valueChanged.connect(self.calculate)
        self.dt_bake.dateTimeChanged.connect(self.calculate)

    def _set_times(self, rt: float, ct: float) -> None:
        """Helper to quickly set RT and CT hours simultaneously."""
        self.spin_rt.blockSignals(True)
        self.spin_ct.blockSignals(True)
        self.slider_rt.blockSignals(True)
        self.slider_ct.blockSignals(True)

        self.spin_rt.setValue(rt)
        self.slider_rt.setValue(int(rt * 2))
        self.spin_ct.setValue(ct)
        self.slider_ct.setValue(int(ct))

        self.spin_rt.blockSignals(False)
        self.spin_ct.blockSignals(False)
        self.slider_rt.blockSignals(False)
        self.slider_ct.blockSignals(False)
        self.calculate()

    def calculate(self) -> None:
        """Run calculations and update all UI elements in real time."""
        oil_p = self.spin_oil.value() if self.check_oil.isChecked() else 0.0
        knead_key = self.combo_knead.currentData() or "stand_mixer"
        target_dt = self.dt_bake.dateTime().toPython()

        inp = PizzaCalculationInput(
            ball_count=self.spin_balls.value(),
            ball_weight_g=float(self.spin_weight.value()),
            rt_hours=self.spin_rt.value(),
            ct_hours=self.spin_ct.value(),
            rt_temp_c=self.spin_temp_rt.value(),
            ct_temp_c=self.spin_temp_ct.value(),
            hydration_pct=self.spin_hydration.value(),
            salt_pct=self.spin_salt.value(),
            oil_pct=oil_p,
            knead_method=knead_key,
            target_bake_time=target_dt,
        )

        res = calculate_pizza_recipe(inp)
        self.last_result = res

        # Update cards
        self.card_flour.update_values(
            f"{res.flour_g:.1f} g", "Caputo Nuvola Tipo 0 (100%)"
        )
        self.card_water.update_values(
            f"{res.water_g:.1f} g", f"{res.hydration_pct:.1f}% hydratacji"
        )

        # Format yeast nicely (e.g. 1.78g)
        yeast_note = (
            f"{res.fresh_yeast_pct:.3f}% mąki • Lievito fresco\n(zważ na wadze 0.01g)"
        )
        self.card_yeast.update_values(f"{res.fresh_yeast_g:.2f} g", yeast_note)

        oil_txt = (
            f" + {res.oil_g:.1f}g oliwy" if self.check_oil.isChecked() else " (brak)"
        )
        self.card_salt.update_values(
            f"{res.salt_g:.1f} g", f"{res.salt_pct:.1f}% soli drobnej{oil_txt}"
        )

        water_temp_color = "#38A169"
        water_temp_desc = "Optymalna temperatura"
        if res.recommended_water_temp_c <= 6.0:
            water_temp_color = "#3182CE"
            water_temp_desc = "Woda mocno schłodzona z lodem!"
        elif res.recommended_water_temp_c >= 20.0:
            water_temp_color = "#DD6B20"
            water_temp_desc = "Woda letnia / pokojowa"

        self.card_water_temp.update_values(
            f"{res.recommended_water_temp_c:.1f} °C", water_temp_desc, water_temp_color
        )

        self.card_total.update_values(
            f"{res.total_dough_weight_g:.0f} g",
            f"{inp.ball_count} szt. × {inp.ball_weight_g:.0f} g",
        )

        # Update Alert / Pro-Tip Box
        alert_html = []
        if res.schedule and res.schedule[0].timestamp < datetime.now():
            start = res.schedule[0].timestamp.strftime("%d.%m %H:%M")
            alert_html.append(
                "<p style='color: #FC8181; margin: 3px 0;'>⚠️ <b>Uwaga:</b> "
                f"harmonogram musiałby się zacząć w przeszłości ({start}). "
                "Przesuń godzinę pieczenia na później albo skróć czasy RT/CT.</p>"
            )
        if res.warnings:
            for w in res.warnings:
                alert_html.append(
                    f"<p style='color: #FC8181; margin: 3px 0;'>⚠️ <b>Uwaga:</b> {w}</p>"
                )
        if res.pro_tips:
            for t in res.pro_tips:
                alert_html.append(
                    f"<p style='color: #68D391; margin: 3px 0;'>💡 <b>Wskazówka:</b> {t}</p>"
                )
        if not alert_html:
            alert_html.append(
                "<p style='color: #A0AEC0; margin: 3px 0;'>✅ Parametry w idealnym oknie dla Caputo Nuvola. "
                "Ciasto uzyska maksymalną elastyczność i spektakularnie wysokie, puszyste cornicione (canotto).</p>"
            )

        self.alert_box.setHtml("".join(alert_html))

        # Update Timeline Schedule
        sched_lines = []
        sched_lines.append(
            f"=== HARMONOGRAM PIECZENIA PIZZY ({inp.ball_count}x {inp.ball_weight_g:.0f}g) ==="
        )
        sched_lines.append(
            f"Docelowa godzina wypieku: {target_dt.strftime('%A, %d.%m.%Y, godz. %H:%M')}\n"
        )

        for i, s in enumerate(res.schedule, 1):
            time_str = s.timestamp.strftime("%Y-%m-%d %H:%M")
            sched_lines.append(f"[{time_str}] {s.title.upper()}")
            sched_lines.append(f"   {s.description}\n")

        self.sched_text.setPlainText("\n".join(sched_lines))

    def copy_recipe_to_clipboard(self) -> None:
        """Copy formatted recipe summary to system clipboard."""
        if not self.last_result:
            return
        res = self.last_result
        text = (
            f"🍕 RECEPTURA NA PIZZĘ NEAPOLITAŃSKĄ (Caputo Nuvola)\n"
            f"================================================\n"
            f"Liczba kulek: {self.spin_balls.value()} szt. x {self.spin_weight.value()} g\n"
            f"Całkowita masa ciasta: {res.total_dough_weight_g:.0f} g\n\n"
            f"SKŁADNIKI:\n"
            f"• Mąka Caputo Nuvola (Tipo 0): {res.flour_g:.1f} g (100%)\n"
            f"• Woda: {res.water_g:.1f} g ({res.hydration_pct:.1f}%)\n"
            f"• Świeże drożdże (Lievito di birra fresco): {res.fresh_yeast_g:.2f} g ({res.fresh_yeast_pct:.3f}%)\n"
            f"• Sól morska drobna: {res.salt_g:.1f} g ({res.salt_pct:.1f}%)\n"
        )
        if self.check_oil.isChecked():
            text += f"• Oliwa z oliwek: {res.oil_g:.1f} g ({res.oil_pct:.1f}%)\n"
        text += (
            f"\nWARUNKI:\n"
            f"• Temp. wody do wyrobienia: {res.recommended_water_temp_c:.1f}°C\n"
            f"• Czas w temp. pokojowej ({self.spin_temp_rt.value()}°C): {self.spin_rt.value()}h\n"
            f"• Czas w lodówce ({self.spin_temp_ct.value()}°C): {self.spin_ct.value()}h\n"
        )
        QApplication.clipboard().setText(text)
        self.statusBar().showMessage(
            "✅ Pomyślnie skopiowano recepturę do schowka!", 3500
        )

    def copy_schedule_to_clipboard(self) -> None:
        """Copy schedule to clipboard."""
        text = self.sched_text.toPlainText()
        QApplication.clipboard().setText(text)
        self.statusBar().showMessage(
            "✅ Pomyślnie skopiowano harmonogram do schowka!", 3500
        )

    def _populate_masterclass_guide(self) -> None:
        """Populate the Masterclass tab with restaurant-grade guidance."""
        html = """
        <h2 style='color: #FBD38D; margin-top: 0;'>Caputo Nuvola & Pizza Contemporanea – Sekret Restaurant Grade</h2>
        
        <p>Mąka <b>Caputo Nuvola Tipo "0"</b> została zaprojektowana we współpracy z mistrzem świata pizza contemporanea <b>Vincenzo Capuano</b>. 
        Jej celem jest osiągnięcie napowietrzonego, spektakularnie wyrośniętego rantu (tzw. <i>cornicione a canotto</i>), 
        który pozostaje niewiarygodnie lekki, chrupiący z zewnątrz i rozpływający się w ustach.</p>

        <h3 style='color: #ED8936;'>1. Specyfikacja Techniczna Mąki Nuvola</h3>
        <ul>
            <li><b>Siła (W):</b> 270 ÷ 290 – średnio-wysoka siła. Zapewnia doskonałą stabilność pęcherzy gazowych.</li>
            <li><b>Stosunek elastyczności (P/L):</b> 0.50 ÷ 0.60 – optymalnie zrównoważony. Ciasto jest bardzo rozciągliwe (wysoka rozciągliwość), nie kurczy się podczas stesury i nie rwie pod własnym ciężarem.</li>
            <li><b>Białko:</b> 12.50% – wysoka jakość glutenu umożliwiająca wysoką hydratację – przepisy na Nuvoli mieszczą się zwykle w ok. 63-75%, najczęściej ok. 70%.</li>
            <li><b>Czas dojrzewania:</b> Mulino Caputo podaje, że Nuvola nadaje się do długich odpoczynków, a dla klasycznego ciasta idealnie ok. 72 h
            (ok. 48 h w lodówce + ok. 24 h w ~22°C). Dłuższe przetrzymywanie grozi degradacją siatki glutenowej przez proteolizę enzymatyczną.</li>
        </ul>

        <h3 style='color: #ED8936;'>2. Dlaczego Wyłącznie Świeże Drożdże (Lievito di Birra Fresco)?</h3>
        <ul>
            <li><b>Czystość profilu aromatycznego:</b> W przeciwieństwie do drożdży suchych (IDY/suszone aktywne), świeże drożdże nie zawierają martwych komórek otoczkowych bogatych w glutation. Glutation rozluźnia siatkę glutenową i nadaje ciastu niepożądany "drożdżowy/chlebowy" posmak.</li>
            <li><b>Stopniowa, łagodna kinetyka:</b> W chłodzie (4°C) świeże drożdże pracują powoli i równomiernie, nie powodując przedwczesnego zakwaszenia ciasta.</li>
            <li><b>Brak potrzeby cukru:</b> Prawdziwe ciasto neapolitańskie NIGDY nie zawiera cukru ani miodu. Świeże drożdże doskonale żywią się maltozą uwalnianą ze skrobi przez naturalne enzymy mąki Nuvola.</li>
        </ul>

        <h3 style='color: #ED8936;'>3. Reguła Bilansu Temperatur (Zasada 55 / T_water)</h3>
        <p>Docelowa temperatura ciasta po wyrobieniu (<i>temperatura di chiusura</i>) MUSI wynosić <b>23°C – 24°C</b>. 
        Gdy ciasto jest zbyt ciepłe (&gt; 25°C), fermentacja wymyka się spod kontroli, a gluten staje się lepki. 
        Ponieważ mikser planetarny wytwarza tarcie ok. 7-8°C, woda używana do wyrobienia bardzo często musi mieć <b>zaledwie 4-8°C</b> (woda z lodówki!).</p>

        <h3 style='color: #ED8936;'>4. Technika Wyrabiania przy Hydratacji 70% (Metoda "A Filo")</h3>
        <ol>
            <li><b>Krok 1 (Baza):</b> Wlej do misy 80% wyliczonej zimnej wody i rozpuść w niej odważone świeże drożdże. Wsyp całą mąkę Caputo Nuvola.</li>
            <li><b>Krok 2 (Incordatura):</b> Wyrabiaj na 1. biegu przez ok. 3-4 minuty, aż mąka całkowicie wchłonie wodę i powstanie jednolita masa.</li>
            <li><b>Krok 3 (Sól):</b> Wsyp sól morską. Sól działa ściągająco na siatkę glutenową, utwardzając włókna.</li>
            <li><b>Krok 4 ("A filo"):</b> Zwiększ prędkość na bieg 2 i dolewaj pozostałe 20% wody cienkim strumieniem (a filo), w 3-4 porcjach. Każdą kolejną porcję dolewaj dopiero wtedy, gdy ciasto wchłonie poprzednią i odkleja się od ścianek misy!</li>
            <li><b>Test okna (Windowpane test):</b> Prawidłowo wyrobione ciasto Nuvola pozwala rozciągnąć cienką, przezroczystą membranę bez rozerwania.</li>
        </ol>

        <h3 style='color: #ED8936;'>5. Składania Wzmacniające (Pieghe di Rinforzo)</h3>
        <p>Po wyrobieniu wyjmij ciasto na lekko naoliwiony blat i odczekaj 10 minut. 
        Wykonaj 2 lub 3 serie złożeń typu <i>coil fold</i> lub <i>slap & fold</i> w odstępach 15 minut. 
        To kluczowy moment budujący napięcie powierzchniowe przy wysokiej hydratacji.</p>

        <h3 style='color: #ED8936;'>6. Staglio, Pirlatura i Appretto</h3>
        <ul>
            <li><b>Staglio:</b> Porcjuj ciasto szpachelką. Nie szarp kęsów ciasta rękami, aby nie uszkodzić wykształconych komórek gazowych.
            Przy dojrzewaniu w lodówce kulkuj <b>pod koniec puntaty, przed lodówką</b> – zimny blok z lodówki jest sztywny, trudno go równo podzielić,
            a świeżo uformowane kulki potrzebowałyby potem 5-6 h, żeby się zrelaksować.</li>
            <li><b>Pirlatura:</b> Zwiń kęs w kulkę, naciągając zewnętrzną powierzchnię po blacie ruchem obrotowym i zaciskając spód.</li>
            <li><b>Appretto:</b> Po wyjęciu z lodówki kulki muszą garować w szczelnej skrzynce (cassetta) przez min. 3-4 godziny w temperaturze pokojowej – bez otwierania i przekładania. <b>NIGDY nie rozciągaj zimnego ciasta!</b> Zimne ciasto stawia opór, kurczy się i pęka.</li>
        </ul>

        <h3 style='color: #ED8936;'>7. Mistrzowska Stesura (Otwieranie) – Zakaz Wałka!</h3>
        <ul>
            <li>Wyjmij kulkę szpachelką pod kątem, unikając deformacji.</li>
            <li>Używaj <b>wyłącznie semoli di grano duro rimacinata</b> jako podsypki (zwykła mąka 00 pali się w piecu na popiół i nadaje gorzki posmak).</li>
            <li>Opuszkami palców wypychaj pęcherze powietrza <b>ze środka kuli na zewnątrz</b>, pozostawiając nietknięty brzeg o szerokości ok. 1.5 - 2 cm (cornicione).</li>
            <li>To właśnie w ten sposób uzyskasz słynne puszyste, napowietrzone wnętrze rantu (efekt canotto)!</li>
        </ul>
        """
        self.guide_text.setHtml(html)


def run_gui() -> None:
    """Launch the pizza calculator desktop application."""
    if sys.platform == "win32":
        # Own taskbar group + icon instead of the generic python.exe one.
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "PizzaCalculator.CaputoNuvola"
            )
        except (AttributeError, OSError):
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("Neapolitan Pizza Calculator")
    app.setStyle("Fusion")

    # Ensure consistent dark palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#15181E"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#E2E8F0"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#0F1217"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#1E232D"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor("#FBD38D"))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#15181E"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#F7FAFC"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#2D3748"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#F7FAFC"))
    palette.setColor(QPalette.ColorRole.BrightText, QColor("#ED8936"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#DD6B20"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(palette)

    window = PizzaCalculatorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_gui()
