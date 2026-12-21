"""Session-only privacy controls. No generated text belongs in QSettings."""
import math
import time
from PySide6.QtCore import QMimeData, QTimer, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
    QDialogButtonBox, QLabel, QLineEdit, QVBoxLayout)

# length, clipboard seconds, reveal seconds, result minutes, history
PROFILES = {'standard': (20, 30, 10, 15, True),
            'high': (32, 15, 5, 5, False),
            'maximum': (64, 10, 3, 1, False)}


class SecretOutput(QLineEdit):
    """Route normal keyboard and menu copies through the protected copy path."""
    def keyPressEvent(self, event):
        if event.matches(QKeySequence.StandardKey.Copy):
            if self.hasSelectedText() and self.echoMode() == self.EchoMode.Normal:
                self.window().copy_secret(self.selectedText())
            event.accept()
            return
        super().keyPressEvent(event)


class Privacy:
    def init_privacy(self):
        self.profile = self.settings.value('security/profile', 'standard', type=str)
        if self.profile not in PROFILES:
            self.profile = 'standard'
        self.history_enabled = (self.profile != 'maximum' and self.settings.value(
            'security/history', PROFILES[self.profile][4], type=bool))
        self._history_dialog = None
        self._history_mask = None
        self.clipboard_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._history_times = []
        self._result_minutes = self.settings.value('security/result_minutes',
                                                   PROFILES[self.profile][3], type=int)
        if self._result_minutes not in (1, 5, 15, 30):
            self._result_minutes = PROFILES[self.profile][3]
        self.length.setValue(PROFILES[self.profile][0])
        self.history_button.setEnabled(self.history_enabled)
        self.output.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.output.setDragEnabled(False)
        self.reveal_timer = QTimer(self)
        self.result_timer = QTimer(self)
        self.expiry_timer = QTimer(self)
        for timer in (self.reveal_timer, self.result_timer, self.expiry_timer):
            timer.setSingleShot(True)
            timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.reveal_timer.timeout.connect(lambda: self.show_button.setChecked(False))
        self.result_timer.timeout.connect(self.clear_result)
        self.expiry_timer.timeout.connect(self.expire_history)
        self.countdown_timer = QTimer(self)
        self.countdown_timer.setInterval(100)
        self.countdown_timer.timeout.connect(self.refresh_countdown)
        QApplication.clipboard().dataChanged.connect(self.clipboard_changed)

    def privacy_settings(self, checked=False, *, initial=None):
        tr = self._t
        dialog = QDialog(self)
        dialog.setWindowTitle(tr('Sicherheitsprofile'))
        box = QVBoxLayout(dialog)
        profiles = QComboBox()
        for key, name in zip(PROFILES, ('Standard', 'Hoch', 'Maximal')):
            profiles.addItem(tr(name), key)
        profiles.setCurrentIndex(profiles.findData(initial or self.profile))
        box.addWidget(profiles)
        summary = QLabel()
        box.addWidget(summary)
        remember = QCheckBox(tr('Sitzungsverlauf aktivieren (15 Minuten je Eintrag)'))
        box.addWidget(remember)
        box.addWidget(QLabel(tr('Ergebnis automatisch löschen nach')))
        minutes = QComboBox()
        for n in (1, 5, 15, 30):
            minutes.addItem(f'{n} min', n)
        box.addWidget(minutes)
        note = QLabel(tr('Übernehmen aktiviert das automatische Leeren und Verbergen. '
                         'Ergebnis und deaktivierter Verlauf werden gelöscht.'))
        note.setWordWrap(True)
        box.addWidget(note)

        def preview():
            key = profiles.currentData()
            length, clip, reveal, duration, enabled = PROFILES[key]
            summary.setText(tr('Zeichen · Zwischenablage · Sichtbarkeit') +
                            f'\n{length}  ·  {clip} s  ·  {reveal} s')
            remember.setEnabled(key != 'maximum')
            remember.setChecked(enabled)
            minutes.setCurrentIndex(minutes.findData(duration))

        preview()
        if initial is None:
            remember.setChecked(self.history_enabled)
            minutes.setCurrentIndex(minutes.findData(self._result_minutes))
        profiles.currentIndexChanged.connect(preview)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        box.addWidget(buttons)
        if dialog.exec():
            self.apply_security(profiles.currentData(), remember.isChecked(), minutes.currentData())
        dialog.deleteLater()

    def apply_security(self, profile, history, minutes):
        length, seconds, _, _, _ = PROFILES[profile]
        self.profile = profile
        self.profile_selector.setCurrentIndex(self.profile_selector.findData(profile))
        self.history_enabled = history and profile != 'maximum'
        self._result_minutes = minutes
        self.settings.setValue('security/profile', profile)
        self.settings.setValue('security/history', self.history_enabled)
        self.settings.setValue('security/result_minutes', minutes)
        if not self.history_enabled:
            self.purge_history()
        self.history_button.setEnabled(self.history_enabled)
        self.clear_copied_password()
        self.clear_clipboard_checkbox.setChecked(True)
        self.clipboard_timeout_combo.setCurrentIndex(self.clipboard_timeout_combo.findData(seconds))
        self.privacy_focus_checkbox.setChecked(True)
        if not self._phrase_mode:
            self.length.setValue(length)
        self.clear_result()

    def clear_result(self):
        self.result_timer.stop()
        self.show_button.setChecked(False)
        self.output.clear()
        self._last_entropy_bits = 0.0
        self._set_ui(self.strength_label, '🛡  Stärke: --')
        self.strength_bar.setValue(0)
        self._set_ui(self.ocean_strength_value, '--')

    def record_secret(self, kind, secret):
        self.result_timer.start(self._result_minutes * 60000)
        if self.history_enabled:
            self._history.append((kind, secret))
            self._history_times.append(time.monotonic())
            del self._history[:-20]
            del self._history_times[:-20]
            self.expire_history()

    def expire_history(self):
        now = time.monotonic()
        while self._history_times and now - self._history_times[0] >= 900:
            self._history_times.pop(0)
            self._history.pop(0)
            if self._history_dialog:
                self._history_dialog.reject()
        if self._history_times:
            self.expiry_timer.start(max(1, math.ceil((900 + self._history_times[0] - now) * 1000)))

    def purge_history(self):
        self._history.clear()
        self._history_times.clear()
        self.expiry_timer.stop()
        if self._history_dialog:
            self._history_dialog.reject()

    def copy_secret(self, secret):
        data = QMimeData()
        data.setText(secret)
        data.setData('x-kde-passwordManagerHint', b'secret')
        data.setData('application/x-qt-windows-mime;value="ExcludeClipboardContentFromMonitorProcessing"',
                     b'\x01\x00\x00\x00')
        for name in ('CanIncludeInClipboardHistory', 'CanUploadToCloudClipboard'):
            data.setData(f'application/x-qt-windows-mime;value="{name}"', bytes(4))
        QApplication.clipboard().setMimeData(data)
        self.remember_copied_password(secret)
        self.refresh_countdown()

    def clipboard_changed(self):
        if self._clipboard_secret and QApplication.clipboard().text() != self._clipboard_secret:
            self._clipboard_secret = None
            self.clipboard_timer.stop()
            self.refresh_countdown()

    def refresh_countdown(self):
        remaining = self.clipboard_timer.remainingTime()
        if remaining < 0 or not self._clipboard_secret:
            for clock in (self.countdown, self.other_clock):
                clock.clear()
                clock.set_remaining(0, 1)
            self.countdown_timer.stop()
        else:
            for clock in (self.countdown, self.other_clock):
                clock.setText(self._t('Zwischenablage') + f' · {math.ceil(remaining/1000)} s')
                clock.set_remaining(remaining, self.clipboard_timer.interval())
            if not self.countdown_timer.isActive():
                self.countdown_timer.start()
