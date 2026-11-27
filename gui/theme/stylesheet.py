def build_qss(p: dict[str, str]) -> str:
    return f"""
    QMainWindow, QWidget {{
        background-color: {p['bg']};
        color: {p['text']};
        font-family: "Segoe UI", sans-serif;
        font-size: 13px;
    }}

    #Sidebar {{
        background-color: {p['surface']};
        border-right: 1px solid {p['border']};
    }}

    QTreeWidget {{
        background-color: transparent;
        border: none;
        outline: none;
        padding: 8px 6px;
    }}

    QTreeWidget::item {{
        height: 30px;
        padding-left: 8px;
        border-radius: 4px;
        color: {p['text_muted']};
    }}

    QTreeWidget::item:hover {{
        background-color: {p['hover']};
        color: {p['text']};
    }}

    QTreeWidget::item:selected {{
        background-color: {p['selected']};
        color: {p['text']};
        font-weight: 600;
    }}

    QScrollArea {{
        border: none;
        background-color: {p['bg']};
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

    QPlainTextEdit {{
        background-color: {p['surface_dark']};
        color: {p['text']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        font-family: "Consolas", monospace;
        font-size: 12px;
        padding: 6px;
    }}
    
    #Sidebar, #SidebarScroll, #SidebarContainer {{
        background-color: {p['surface']};
    }}

    #Sidebar {{
        border-right: 1px solid {p['border']};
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
    }}
    QPushButton#SidebarItem:hover {{
        background-color: {p['hover']};
        color: {p['text']};
    }}
    QPushButton#SidebarItem:checked {{
        background-color: {p['selected']};
        color: {p['text']};
        font-weight: 600;
    }}
    """