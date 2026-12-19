"""Offline Qt regressions for safe clipboard cleanup on application exit."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock


@unittest.skipUnless(importlib.util.find_spec('PySide6'), 'PySide6 ist nicht installiert')
class ClipboardExitUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.environment = mock.patch.dict(os.environ, {
            'HOME': cls.temp.name,
            'XDG_CONFIG_HOME': str(Path(cls.temp.name) / 'config'),
            'XDG_DATA_HOME': str(Path(cls.temp.name) / 'data'),
            'QT_QPA_PLATFORM': 'offscreen',
        })
        cls.environment.start()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.addClassCleanup(cls.environment.stop)
        import main
        cls.main = main
        cls.app = main.QApplication.instance() or main.QApplication([])
        if cls.app.platformName() != 'offscreen':
            raise RuntimeError('Clipboard-Tests erfordern die Offscreen-Plattform')

    def assert_temporary_settings(self, settings):
        settings_path = Path(settings.fileName()).resolve()
        if not settings_path.is_relative_to(Path(self.temp.name).resolve()):
            self.fail(f'Unsicherer QSettings-Pfad außerhalb des Temp-Verzeichnisses: {settings_path}')

    def setUp(self):
        settings_class = self.main.QSettings

        def checked_settings(*args, **kwargs):
            # An explicit file avoids Qt's process-wide native config-path cache,
            # which would otherwise affect subsequent UI test classes.
            settings = settings_class(
                str(Path(self.temp.name) / 'clipboard-exit.ini'),
                settings_class.Format.IniFormat,
            )
            self.assert_temporary_settings(settings)
            return settings

        # Check before even the window constructor can write or remove settings.
        with mock.patch.object(self.main, 'QSettings', side_effect=checked_settings):
            self.window = self.main.PasswordWindow(auto_check=False)
        self.addCleanup(self.window.close)
        self.assert_temporary_settings(self.window.settings)
        self.window.settings.clear()
        self.window.clear_clipboard_checkbox.setChecked(True)
        self.clipboard = self.app.clipboard()
        self.addCleanup(self.clipboard.clear)
        self.window.output.setText('exit-test-password')
        self.window.copy()
        self.assertTrue(self.window.clipboard_timer.isActive())

    def test_close_clears_own_password(self):
        self.assertTrue(self.window.close())
        self.assertEqual(self.clipboard.text(), '')
        self.assertIsNone(self.window._clipboard_secret)
        self.assertFalse(self.window.clipboard_timer.isActive())

    def test_close_preserves_newer_clipboard_content(self):
        self.clipboard.setText('newer user content')
        self.window.close()
        self.assertEqual(self.clipboard.text(), 'newer user content')

    def test_close_preserves_password_when_auto_clear_disabled(self):
        self.window.clear_clipboard_checkbox.setChecked(False)
        self.window.output.setText('disabled-password')
        self.window.copy()
        self.window.close()
        self.assertEqual(self.clipboard.text(), 'disabled-password')

    def test_about_to_quit_clears_without_close_and_is_idempotent(self):
        with mock.patch.object(self.window, '_set_ui') as status_update:
            self.app.aboutToQuit.emit()
            self.assertEqual(self.clipboard.text(), '')
            self.assertIsNone(self.window._clipboard_secret)
            self.assertFalse(self.window.clipboard_timer.isActive())
            self.clipboard.setText('newer user content')
            self.window.clear_clipboard_on_exit()
            self.window.clear_clipboard_on_exit()
            self.window.close()
            self.window.clear_clipboard_on_exit()
            self.app.aboutToQuit.emit()
            self.assertEqual(self.clipboard.text(), 'newer user content')
            status_update.assert_not_called()

    def test_exit_method_preserves_newer_content(self):
        self.clipboard.setText('newer user content')
        self.window.clear_clipboard_on_exit()
        self.assertEqual(self.clipboard.text(), 'newer user content')

    def test_exit_method_preserves_password_when_auto_clear_disabled(self):
        self.window.clear_clipboard_checkbox.setChecked(False)
        self.window.output.setText('disabled-password')
        self.window.copy()
        self.window.clear_clipboard_on_exit()
        self.assertEqual(self.clipboard.text(), 'disabled-password')

    def test_sensitive_formats_and_countdown(self):
        data = self.clipboard.mimeData()
        self.assertEqual(bytes(data.data('x-kde-passwordManagerHint')), b'secret')
        self.assertTrue(any('ExcludeClipboardContentFromMonitorProcessing' in fmt
                            for fmt in data.formats()))
        self.assertTrue(self.window.countdown.text())
        self.clipboard.setText('new')
        self.assertFalse(self.window.countdown.text())
        self.assertFalse(self.window.clipboard_timer.isActive())

    def test_profiles_and_session_expiry(self):
        window = self.window
        for key, length, seconds, visible, minutes in (
                ('standard', 20, 30, 10, 15), ('high', 32, 15, 5, 5),
                ('maximum', 64, 10, 3, 1)):
            window.apply_security(key, True, minutes)
            self.assertEqual(window.length.value(), length)
            self.assertEqual(window.clipboard_timeout_combo.currentData(), seconds)
            window.generate()
            window.show_button.setChecked(True)
            self.assertEqual(window.reveal_timer.interval(), visible * 1000)
            self.assertEqual(window.result_timer.interval(), minutes * 60000)
            self.assertEqual(bool(window._history), key != 'maximum')
            window.clear_result()
            self.assertFalse(window.output.text())
            self.assertFalse(window.show_button.isChecked())
            if window._history:
                window._history_times[0] -= 901
                window.expire_history()
                self.assertFalse(window._history)
        window.apply_security('standard', True, 15)

    def test_history_masks_on_selection(self):
        window = self.window
        window.apply_security('standard', True, 15)
        window.history_confirm_checkbox.setChecked(False)
        window.record_secret('Passwort', 'old-test-value')
        window.record_secret('Passwort', 'new-test-value')
        observed = []

        def inspect():
            dialog = window._history_dialog
            entries = dialog.findChild(self.main.QListWidget)
            observed.append(entries.item(0).text())
            button = next(b for b in dialog.findChildren(self.main.QPushButton)
                          if b.text() == window._t('Anzeigen'))
            button.click()
            observed.append(entries.item(0).text())
            entries.setCurrentRow(1)
            observed.append(entries.item(0).text())
            return 0

        with mock.patch.object(self.main.QDialog, 'exec', side_effect=inspect):
            window.show_history()
        self.assertNotIn('new-test-value', observed[0])
        self.assertEqual(observed[1], 'new-test-value')
        self.assertEqual(observed[0], observed[2])
