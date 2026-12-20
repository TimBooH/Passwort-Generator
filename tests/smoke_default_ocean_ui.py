"""Real offscreen GUI regression: Modern Minimal is the default.

This process uses isolated Qt settings so user preferences and Windows registry
are not changed by the smoke test.
"""
import os
import tempfile
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['XDG_CONFIG_HOME'] = tempfile.mkdtemp(prefix='ocean-glass-ui-')

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QScrollArea

QSettings.setDefaultFormat(QSettings.Format.IniFormat)
from main import PasswordWindow
from theme_colors import DEFAULT_SCHEME, preset_colors

app = QApplication([])
app.setStyle('Fusion')
# An earlier GUI test must never leave English active for other smoke tests.
QSettings('TimBooH', 'PasswortGenerator').setValue('ui/language', 'de')
window = PasswordWindow(auto_check=False)
window.resize(1120, 790)
window.show()
for _ in range(5):
    app.processEvents()

assert DEFAULT_SCHEME == 'modern_minimal'
assert not hasattr(window, 'scheme_combo')
assert not hasattr(window, 'bg_combo')
assert not hasattr(window, 'appearance_card')
assert not hasattr(window, 'choose_background_button')
assert not hasattr(window, 'image_mode_combo')
assert 'qlineargradient' not in window.styleSheet()
assert window.settings.value('color_scheme') is None
assert window.settings.value('background_image_path') is None
assert window.background_surface.objectName() == 'appRoot' and '#202226' in window.styleSheet()
assert window.background_surface.isVisible() and window.profile_selector.isVisible()
assert not window.background_surface.findChildren(QScrollArea)
assert window.glass_cards[0].objectName() == 'generator'
assert window.password_mode_button.isVisible()
assert window.profile_selector.isVisible()
assert window.ocean_options_panel.x() < window.ocean_length_panel.x()
assert window.ocean_options_panel.height() == window.ocean_length_panel.height()
assert 'QCheckBox::indicator:checked' in window.styleSheet()
assert 'switch-on.png' in window.styleSheet()
assert 'switch-off.png' in window.styleSheet()
assert window.profile_selector.currentData() == 'standard'
assert window.profile_label.text() == 'Sicherheitsprofil'
assert window.ocean_sections.height() > 150
assert window.increase.isVisible() and window.decrease.isVisible()
assert window.output.height() >= 54
assert window.length_slider.height() >= 30  # Keep the round thumb fully inside its widget.
assert window.length.lineEdit().width() >= 25  # The numeric value must remain readable.
assert window.generate_button.height() >= 55
assert not window.show_button.icon().isNull()
assert window.font().family() == 'Carlito'
assert all(not b.icon().isNull() for b in window.nav_buttons + [window.info_nav_button])
assert not window.copy_top_button.icon().isNull()
assert not window.regenerate_button.icon().isNull()
assert window.symbols.mapTo(window.ocean_options_panel, window.symbols.rect().topLeft()).y() > window.digits.mapTo(window.ocean_options_panel, window.digits.rect().topLeft()).y()
assert 'Modern Minimal' in window.styleSheet()
assert '#126DEC' in window.styleSheet()
assert not window.findChildren(QScrollArea)
assert window.generate_button.width() > 360
assert abs(window.ocean_options_heading.y() - window.ocean_length_heading.y()) <= 2
assert window.profile_selector.count() == 3
window.increase.click()
assert window.length.value() == 21 and window.length_slider.value() == 21
window.decrease.click()
assert window.length.value() == 20
from unittest.mock import patch
with patch.object(window, 'privacy_settings') as choose:
    window.profile_selector.setCurrentIndex(2)
    window.profile_selector.activated.emit(2)
    choose.assert_called_once_with(initial='maximum')
    assert window.profile_selector.currentData() == window.profile == 'standard'
window.apply_security('high', True, 5)
assert window.profile_selector.currentData() == 'high' and window.length.value() == 32
window.apply_security('standard', True, 15)
window.generate()
window.copy()
assert window.countdown.fraction > 0
window.clear_copied_password()
assert not window.countdown.text() and window.countdown.fraction == 0
assert window.ocean_options_panel.isVisible()
assert window.ocean_length_panel.isVisible()
assert window.output.isVisible()
assert window.ocean_strength_value.isVisible()
assert not window.strength_label.isVisible()
assert window.ocean_options_heading.text() == 'Optionen'
assert window.ocean_length_heading.text() == 'Passwort-Länge'

# This is the real interactive program, including passwords, modes and settings.
window.generate()
assert len(window.output.text()) == window.length.value()
window.switch_mode(True)
assert window.passphrase_mode_button.isChecked() and window.length.maximum() == 10
window.generate()
assert window.output.text()
window.switch_mode(False)

# Even saved legacy color/background choices cannot alter the fixed theme.
window.settings.setValue('color_scheme', 'glass_light')
window.settings.setValue('background_color', '#FFFFFF')
window.settings.setValue('background_image_path', '/tmp/no-longer-allowed.png')
window.apply_colors()
assert window.background_surface.objectName() == 'appRoot' and '#202226' in window.styleSheet()
assert 'qlineargradient' not in window.styleSheet()
window.settings.remove('color_scheme')
window.settings.remove('background_color')
window.settings.remove('background_image_path')
window.tabs.setCurrentIndex(1)
assert window.language_card.isVisible()
assert window.security_card.isVisible()

# All pages, both languages and small-window layouts still work.
window.language_combo.setCurrentIndex(window.language_combo.findData('en'))
app.processEvents()
window.tabs.setCurrentIndex(0)
assert window.password_mode_button.text() == 'Password'
assert window.profile_label.text() == 'Security profile'
assert window.ocean_options_heading.text() == 'Options'
assert window.ocean_length_heading.text() == 'Password length'
for width, height in ((530, 700), (850, 760), (1100, 820)):
    window.resize(width, height)
    for index in (0, 1, 2, 3):
        window.tabs.setCurrentIndex(index)
        app.processEvents()
        assert window.tabs.currentIndex() == index
    window.tabs.setCurrentIndex(0)
    app.processEvents()
    assert window.password_mode_button.isVisible()
    assert window.generate_button.isVisible()
assert window.grab().width() >= 1100
window.close()
app.processEvents()

# Preferences remain selected after a new window is created.
again = PasswordWindow(auto_check=False)
assert again.background_surface.objectName() == 'appRoot' and '#202226' in again.styleSheet()
assert not hasattr(again, 'scheme_combo')
assert not hasattr(again, 'appearance_card')
again.language_combo.setCurrentIndex(again.language_combo.findData('de'))
app.processEvents()
again.close()
QSettings('TimBooH', 'PasswortGenerator').setValue('ui/language', 'de')
print('Modern Minimal default, profiles, screenshot layout and bilingual pages OK')
