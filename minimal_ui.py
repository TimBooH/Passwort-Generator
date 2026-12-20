"""Midnight Glass Qt surfaces and compact, native keyboard-accessible controls."""
from PySide6.QtCore import QRectF, Qt, QSize
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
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
            p.setPen(QColor('#F7F5FF'))
            label = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideRight,
                                                  max(0, self.width() - 50))
            p.drawText(self.rect().adjusted(0, 0, -46, 0),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, label)
            x, y = self.width() - 40, (self.height() - 20) / 2
            p.setPen(Qt.PenStyle.NoPen)
            track = QLinearGradient(x, y, x + 38, y + 20)
            track.setColorAt(0, QColor('#C398FF' if self.isChecked() else '#8D879B'))
            track.setColorAt(1, QColor('#8342F4' if self.isChecked() else '#605B70'))
            p.setBrush(track)
            p.drawRoundedRect(QRectF(x, y, 38, 20), 10, 10)
            p.setBrush(QColor('white'))
            p.drawEllipse(QRectF(x + (20 if self.isChecked() else 2), y + 2, 16, 16))
            if self.hasFocus():
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor('#DEC8FF'), 1))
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
            color = ('#443E56', '#FF6969', '#FF9C53', '#FFCF58', '#A483F7', '#B287FF')[filled]
            fill = QLinearGradient(0, self.height()/2 - 5, 0, self.height()/2 + 5)
            fill.setColorAt(0, QColor(color).lighter(115))
            fill.setColorAt(1, QColor(color).darker(108))
            for i in range(5):
                if i < filled:
                    p.setBrush(fill)
                else:
                    p.setBrush(QColor('#443E56'))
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
            p.setPen(QPen(QColor('#50465D'), 3))
            p.drawEllipse(rect)
            p.setPen(QPen(QColor('#BF96FF'), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(rect, 90*16, -round(5760*self.fraction))
        finally:
            p.end()


def stylesheet(compact):
    off, on = switch_png_paths()
    return """
    /* Midnight Glass */
    QMainWindow, QDialog, #appRoot {background: #100F18; color: #F7F5FF;}
    QFrame#appRoot {
        background: qradialgradient(cx:0.01,cy:0.12,radius:0.48,fx:0.01,fy:0.12,
            stop:0 #653696, stop:0.22 #40225F, stop:0.60 #1A142A, stop:1 #0E0D16);
    }
    QFrame#contentColumn {
        background: qradialgradient(cx:1,cy:0.79,radius:0.55,fx:1,fy:0.79,
            stop:0 rgba(132,61,239,166),stop:0.45 rgba(82,39,153,95),stop:1 rgba(40,20,78,0));
    }
    QWidget {color: #F7F5FF; font-size: SIZEpx; selection-background-color: #6345A0;}
    QLabel, QCheckBox, QStackedWidget, QFrame#generator {background: transparent; border: none;}
    QFrame#panel, #infoCreatorCard, #infoHelpCard, QFrame#oceanLengthPanel, QFrame#oceanOptionPanel {
        background: qlineargradient(x1:0,y1:0,x2:0.9,y2:1,stop:0 rgba(66,60,85,155),
            stop:0.55 rgba(38,35,54,170),stop:1 rgba(37,30,57,156));
        border:1px solid rgba(184,154,228,121); border-top-color:rgba(222,207,255,140); border-radius:14px;
    }
    #panelTitle, #oceanPanelHeading {font-size: HEADpx; font-weight: 700;}
    #topNav {border-bottom:1px solid rgba(203,177,255,65);}
    #profileBox {background:rgba(155,132,205,20); border:1px solid rgba(218,198,255,78); border-radius:8px;}
    #oceanPanelHeading {padding-bottom: 9px; border-bottom:1px solid rgba(219,201,255,44);}
    #globalStatus, #lengthLimit, #clipboardClock {color: #D0C9DF; font-size: 14px;}
    QPushButton, QComboBox, QLineEdit, QSpinBox, QListWidget, QTextBrowser {
        background: rgba(57,49,76,150); border: 1px solid #605672; border-radius: 7px;
        padding: 5px 9px; min-height: 19px;
    }
    QComboBox QAbstractItemView, QMenu {background: #211D30; color: white; selection-background-color:#63449D;}
    QPushButton:hover, QComboBox:hover {background: #39334D; border-color: #A894CE;}
    QPushButton:pressed {background: #211D2C;}
    QPushButton:disabled, QComboBox:disabled, QCheckBox:disabled {color: #A19AAE;}
    QPushButton#navButton, QPushButton#infoNavButton {
        background:transparent; border:1px solid transparent; border-radius:9px;
        font-size:NAVpx; padding: 2px 6px;
    }
    QPushButton#navButton:checked, QPushButton#infoNavButton:checked {background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(168,117,252,95),stop:1 rgba(110,67,182,105));
        border-color:#9673C9; font-weight:700;}
    QPushButton#navButton[updateAvailable="true"] {color:#D8ACFF;}
    QPushButton#modeButton {padding: 2px 9px;}
    QPushButton#modeButton:checked {background:#412E61; border-color:#9771CD;}
    QPushButton#bottomAction, QPushButton#analysisButton, QPushButton#advancedPasswordRulesButton {
        background:transparent; border:1px solid transparent; padding: 4px 6px;
    }
    QPushButton#bottomAction:hover, QPushButton#analysisButton:hover,
    QPushButton#advancedPasswordRulesButton:hover, QPushButton#navButton:hover,
    QPushButton#infoNavButton:hover {background:#39304F;}
    QFrame#resultFrame {background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 rgba(59,50,80,170),stop:1 rgba(34,30,49,194));
        border:1px solid #8770A9; border-radius:13px;}
    QLineEdit#passwordOutput {font-family:"DejaVu Sans Mono"; font-size:PASSpx; background:transparent;
        border:none; padding: 0 8px; selection-background-color:#7651AF;}
    QPushButton#squareAction {padding:0; min-width:36px;}
    QPushButton#squareAction:checked {background:#513676;}
    QPushButton#generatePasswordButton, QPushButton#primaryButton {
        background:qlineargradient(x1:0,y1:0,x2:0.15,y2:1,stop:0 #D4B7FF,stop:0.5 #BB96FF,stop:1 #A878F8);
        border:1px solid #D6B9FF; color:#130B22; font-weight:700; border-radius:10px;
    }
    QPushButton#generatePasswordButton {font-size:HEADpx;}
    QPushButton#generatePasswordButton:hover, QPushButton#primaryButton:hover {background:#CBAAFF;}
    QPushButton#generatePasswordButton:pressed, QPushButton#primaryButton:pressed {background:#AE82FA;}
    QPushButton:focus, QComboBox:focus, QSpinBox:focus, QLineEdit:focus {border:1px solid #CCAAFF;}
    QSpinBox#lengthNumber {font-size:HEADpx; font-weight:700; padding:2px;}
    QSpinBox#lengthNumber::up-button, QSpinBox#lengthNumber::down-button {width:0; height:0;}
    QSpinBox#lengthNumber QLineEdit {border:none; padding:0; background:transparent; font-size:HEADpx;}
    QSlider::groove:horizontal {height:5px; background:#71687F; border-radius:2px;}
    QSlider::sub-page:horizontal {background:#AA79FF; border-radius:2px;}
    QSlider::handle:horizontal {background:#FFFFFF; border:2px solid #AA79FF;
        width:16px; height:16px; margin:-8px 0; border-radius:10px;}
    QCheckBox {spacing:9px; min-height:24px;}
    QCheckBox::indicator {width:34px; height:19px;}
    QCheckBox::indicator:unchecked {image: url("OFFPATH");}
    QCheckBox::indicator:checked {image: url("ONPATH");}
    QProgressBar {background:#312B40; border:none; border-radius:4px;}
    QProgressBar::chunk {background:#AA79FF; border-radius:4px;}
    QToolTip {background:#292435; color:white; border:1px solid #74658C; padding:5px;}
    """.replace('OFFPATH', off).replace('ONPATH', on).replace(
        'SIZEpx', '14px' if compact else '17px').replace(
        'HEADpx', '18px' if compact else '22px').replace(
        'NAVpx', '15px' if compact else '18px').replace(
        'PASSpx', '18px' if compact else '24px')
