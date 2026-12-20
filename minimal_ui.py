"""Flat Qt surfaces and compact, native keyboard-accessible controls."""
from PySide6.QtCore import QRectF, Qt, QSize
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QFrame, QLabel, QProgressBar, QVBoxLayout
from ocean_checkmark import switch_png_paths


class Panel(QFrame):
    def __init__(self, title):
        super().__init__()
        self.setObjectName('panel')
        column = QVBoxLayout(self)
        self.header = QLabel(title)
        self.header.setObjectName('panelTitle')
        column.addWidget(self.header)
        self.body = QVBoxLayout()
        column.addLayout(self.body)


class OptionSwitch(QCheckBox):
    """Keep the text aligned left, with a consistent switch column at right."""
    def sizeHint(self):
        return QSize(self.fontMetrics().horizontalAdvance(self.text()) + 58,
                     max(28, self.fontMetrics().height() + 6))

    def minimumSizeHint(self):
        return QSize(150, self.sizeHint().height())

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            if not self.isEnabled():
                p.setOpacity(.48)
            p.setPen(QColor('#F4F6FA'))
            label = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideRight,
                                                  max(0, self.width() - 50))
            p.drawText(self.rect().adjusted(0, 0, -46, 0),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, label)
            x, y = self.width() - 40, (self.height() - 20) / 2
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor('#167CFA' if self.isChecked() else '#636B76'))
            p.drawRoundedRect(QRectF(x, y, 38, 20), 10, 10)
            p.setBrush(QColor('white'))
            p.drawEllipse(QRectF(x + (20 if self.isChecked() else 2), y + 2, 16, 16))
            if self.hasFocus():
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor('#8CCAFF'), 1))
                p.drawRoundedRect(QRectF(x - 1, y - 2, 40, 24), 12, 12)
        finally:
            p.end()


class StrengthMeter(QProgressBar):
    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            gap = 9
            width = (self.width() - 4 * gap) / 5
            score = max(0, self.value())
            filled = min(5, (score + 19) // 20)
            color = ('#414750', '#FF6969', '#FF9C53', '#FFCF58', '#58D695', '#43D98A')[filled]
            for i in range(5):
                p.setBrush(QColor(color if i < filled else '#414750'))
                p.drawRoundedRect(QRectF(i * (width + gap), (self.height()-9)/2, width, 9), 4, 4)
        finally:
            p.end()


class ClipboardClock(QLabel):
    def __init__(self):
        super().__init__()
        self.fraction = 0

    def set_remaining(self, remaining, total):
        self.fraction = min(1, max(0, remaining) / max(1, total))
        self.setContentsMargins(32 if self.fraction else 0, 0, 0, 0)
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.fraction:
            return
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            rect = QRectF(3, (self.height()-20)/2, 20, 20)
            p.setPen(QPen(QColor('#515964'), 3))
            p.drawEllipse(rect)
            p.setPen(QPen(QColor('#38ACFF'), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(rect, 90*16, -round(5760*self.fraction))
        finally:
            p.end()


def stylesheet(compact):
    off, on = switch_png_paths()
    return """
    /* Modern Minimal */
    QMainWindow, QDialog, #appRoot {background: #202226; color: #F2F4F9;}
    QWidget {color: #F2F4F9; font-size: SIZEpx; selection-background-color: #215CA8;}
    QLabel, QCheckBox, QStackedWidget, QFrame#generator {background: transparent; border: none;}
    QFrame#panel, #infoCreatorCard, #infoHelpCard {
        background: #272A2F; border: 1px solid #40454C; border-radius: 7px;
    }
    #panelTitle, #oceanPanelHeading {font-size: HEADpx; font-weight: 700;}
    #topNav {border-bottom: 1px solid #44494F;}
    QFrame#oceanLengthPanel {border: none; border-left: 1px solid #484C53;}
    #oceanPanelHeading {padding-bottom: 5px;}
    #globalStatus, #lengthLimit, #clipboardClock {color: #BCC5D0; font-size: 14px;}
    QPushButton, QComboBox, QLineEdit, QSpinBox, QListWidget, QTextBrowser {
        background: #292D32; border: 1px solid #525861; border-radius: 5px;
        padding: 5px 9px; min-height: 19px;
    }
    QComboBox QAbstractItemView, QMenu {background: #2A2D33; color: white; selection-background-color:#175BAA;}
    QPushButton:hover, QComboBox:hover {background: #343A42; border-color: #7A8797;}
    QPushButton:pressed {background: #1B1F25;}
    QPushButton:disabled, QComboBox:disabled, QCheckBox:disabled {color: #959FAE;}
    QPushButton#navButton, QPushButton#infoNavButton {
        background:transparent; border:none; border-radius:0; border-bottom:3px solid transparent;
        font-size:NAVpx; padding: 2px 6px;
    }
    QPushButton#navButton:checked, QPushButton#infoNavButton:checked {border-bottom-color:#30ACFF; font-weight:700;}
    QPushButton#navButton[updateAvailable="true"] {color:#58C3FF;}
    QPushButton#modeButton {padding: 2px 9px;}
    QPushButton#modeButton:checked {background:#223E5D; border-color:#458CD9;}
    QPushButton#bottomAction, QPushButton#analysisButton, QPushButton#advancedPasswordRulesButton {
        background:transparent; border:1px solid transparent; padding: 4px 6px;
    }
    QPushButton#bottomAction:hover, QPushButton#analysisButton:hover,
    QPushButton#advancedPasswordRulesButton:hover, QPushButton#navButton:hover,
    QPushButton#infoNavButton:hover {background:#32363D;}
    QFrame#resultFrame {background:#26292E; border:1px solid #646B74; border-radius:7px;}
    QLineEdit#passwordOutput {font-family:"DejaVu Sans Mono"; font-size:PASSpx; background:transparent;
        border:none; padding: 0 8px; selection-background-color:#176ACC;}
    QPushButton#squareAction {padding:0; min-width:36px;}
    QPushButton#squareAction:checked {background:#18518A;}
    QPushButton#generatePasswordButton, QPushButton#primaryButton {
        background:#126DEC; border:1px solid #3189FF; color:white; font-weight:700; border-radius:6px;
    }
    QPushButton#generatePasswordButton {font-size:HEADpx;}
    QPushButton#generatePasswordButton:hover, QPushButton#primaryButton:hover {background:#227DF7;}
    QPushButton#generatePasswordButton:pressed, QPushButton#primaryButton:pressed {background:#1359B6;}
    QPushButton:focus, QComboBox:focus, QSpinBox:focus, QLineEdit:focus {border:1px solid #8FCBFF;}
    QSpinBox#lengthNumber {font-size:HEADpx; font-weight:700; padding:2px;}
    QSpinBox#lengthNumber::up-button, QSpinBox#lengthNumber::down-button {width:0; height:0;}
    QSpinBox#lengthNumber QLineEdit {border:none; padding:0; background:transparent; font-size:HEADpx;}
    QSlider::groove:horizontal {height:5px; background:#646A72; border-radius:2px;}
    QSlider::sub-page:horizontal {background:#238BFF; border-radius:2px;}
    QSlider::handle:horizontal {background:#FFFFFF; border:2px solid #238BFF;
        width:16px; height:16px; margin:-8px 0; border-radius:10px;}
    QCheckBox {spacing:9px; min-height:24px;}
    QCheckBox::indicator {width:34px; height:19px;}
    QCheckBox::indicator:unchecked {image: url("OFFPATH");}
    QCheckBox::indicator:checked {image: url("ONPATH");}
    QProgressBar {background:#383D43; border:none; border-radius:4px;}
    QProgressBar::chunk {background:#238BFF; border-radius:4px;}
    QToolTip {background:#30353C; color:white; border:1px solid #6F7783; padding:5px;}
    """.replace('OFFPATH', off).replace('ONPATH', on).replace(
        'SIZEpx', '14px' if compact else '17px').replace(
        'HEADpx', '18px' if compact else '22px').replace(
        'NAVpx', '15px' if compact else '18px').replace(
        'PASSpx', '18px' if compact else '24px')
