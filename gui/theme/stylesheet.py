UI_FONT = '"Inter", "Segoe UI Variable", "Segoe UI", sans-serif'
MONO_FONT = '"JetBrains Mono", "Cascadia Code", "Consolas", monospace'


def build_qss(p: dict[str, str]) -> str:
    return f"""
    QWidget {{
        color: {p['text']};
        font-family: {UI_FONT};
        font-size: 13px;
    }}

    QMainWindow, #Page {{
        background-color: {p['bg']};
    }}

    #Sidebar {{
        background-color: {p['surface']};
        border-right: 1px solid {p['border']};
    }}

    QScrollArea, #qt_scrollarea_viewport {{
        border: none;
        background-color: transparent;
    }}

    QPushButton#SidebarHeader {{
        background-color: transparent;
        color: {p['text_muted']};
        text-align: left;
        padding: 6px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }}
    QPushButton#SidebarHeader:hover {{
        color: {p['text']};
    }}

    QPushButton#SidebarItem {{
        background-color: transparent;
        color: {p['text_muted']};
        text-align: left;
        padding: 7px 10px;
        border-radius: 4px;
        font-weight: 500;
        qproperty-hoverColor: {p['hover']};   /* background is faded in by HoverButton */
    }}
    QPushButton#SidebarItem:hover {{
        color: {p['text']};
    }}
    QPushButton#SidebarItem:checked {{
        background-color: {p['selected']};
        color: {p['text']};
        font-weight: 600;
    }}

    QLabel#ErrorText {{
        color: {p['danger']};
    }}

    #SidebarPinned {{
        border-top: 1px solid {p['border']};
    }}

    QComboBox {{
        background-color: {p['surface_dark']};
        border: 1px solid {p['border']};
        border-radius: 4px;
        padding: 6px 8px;
        min-width: 180px;
    }}
    QComboBox:focus {{
        border: 1px solid {p['accent']};
    }}
    QComboBox QAbstractItemView {{
        background-color: {p['surface_dark']};
        border: 1px solid {p['border']};
        selection-background-color: {p['accent']};
        outline: 0;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {p['border']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QPushButton {{
        background-color: {p['accent']};
        color: {p['text']};
        border: none;
        border-radius: 4px;
        padding: 6px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {p['accent_hover']};
    }}
    QPushButton:disabled {{
        background-color: {p['hover']};
        color: {p['text_muted']};
    }}

    QLabel#PageTitle {{
        font-size: 20px;
        font-weight: 700;
    }}
    QLabel#CardTitle {{
        font-size: 15px;
        font-weight: 600;
    }}
    QLabel#Muted {{
        color: {p['text_muted']};
    }}
    QFrame#Card {{
        background-color: {p['surface']};
        border-radius: 8px;
    }}
    QFrame#LogoPanel {{
        background-color: {p['surface_dark']};
        border-bottom: 1px solid {p['border']};
    }}

    QLabel#CurrentTitle {{
        font-size: 16px;
        font-weight: 700;
    }}

    QLabel#TimeReadout {{
        font-family: {MONO_FONT};
        font-size: 12px;
        color: {p['text_muted']};
    }}

    QLabel#StatusDot {{
        background-color: {p['offline']};
        border-radius: 5px;
    }}
    QLabel#StatusDot[state="online"] {{
        background-color: {p['online']};
    }}
    QLabel#StatusDot[state="connecting"] {{
        background-color: {p['warning']};
    }}

    QPushButton[role="start"] {{
        background-color: {p['online']};
    }}
    QPushButton[role="start"]:hover {{
        background-color: {p['online_hover']};
    }}
    QPushButton[role="stop"] {{
        background-color: {p['danger']};
    }}
    QPushButton[role="stop"]:hover {{
        background-color: {p['danger_hover']};
    }}
    QPushButton[role]:disabled {{
        background-color: {p['hover']};
        color: {p['text_muted']};
    }}

    QLabel#Small {{
        color: {p['text_muted']};
        font-size: 11px;
    }}

    QPushButton[role="secondary"] {{
        background-color: {p['selected']};
    }}
    QPushButton[role="secondary"]:hover {{
        background-color: {p['secondary_hover']};
    }}

    QLineEdit, QSpinBox {{
        background-color: {p['surface_dark']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 4px;
        padding: 6px 8px;
        selection-background-color: {p['accent']};
    }}
    QLineEdit:focus, QSpinBox:focus {{
        border: 1px solid {p['accent']};
    }}
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid {p['border']};
        background-color: {p['surface_dark']};
    }}
    QCheckBox::indicator:checked {{
        background-color: {p['accent']};
        border: 1px solid {p['accent']};
    }}

    QSlider::groove:horizontal {{
        height: 6px;
        background: {p['border']};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: {p['accent']};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {p['text']};
        width: 14px;
        height: 14px;
        margin: -4px 0;
        border-radius: 7px;
    }}
    QSlider::sub-page:horizontal:disabled {{
        background: {p['offline']};
    }}
    QSlider::handle:horizontal:disabled {{
        background: {p['text_muted']};
    }}

    QPlainTextEdit {{
        background-color: {p['surface_dark']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        font-family: {MONO_FONT};
        font-size: 12px;
        padding: 6px;
    }}
    """