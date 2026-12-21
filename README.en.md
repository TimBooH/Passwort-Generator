# PasswortGenerator

**Secure passwords and passphrases for Windows and Linux, with one consistent Midnight Glass interface.**

**Language / Sprache:** [Deutsch](README.md) | **English**

[![Release](https://img.shields.io/github/v/release/TimBooH/Passwort-Generator?label=Version)](https://github.com/TimBooH/Passwort-Generator/releases/latest)
[![Linux](https://img.shields.io/github/actions/workflow/status/TimBooH/Passwort-Generator/build-and-release.yml?label=Linux)](https://github.com/TimBooH/Passwort-Generator/actions/workflows/build-and-release.yml)
[![Windows](https://img.shields.io/github/actions/workflow/status/TimBooH/Passwort-Generator/build-windows.yml?label=Windows)](https://github.com/TimBooH/Passwort-Generator/actions/workflows/build-windows.yml)

## Download

| Windows 10/11 (64-bit) | Linux (x86_64, e.g. CachyOS) |
| --- | --- |
| [**Windows installer (.exe)**](https://github.com/TimBooH/Passwort-Generator/releases/latest/download/PasswortGenerator-Setup-x64.exe) | [**Linux AppImage**](https://github.com/TimBooH/Passwort-Generator/releases/latest/download/PasswortGenerator-x86_64.AppImage) |

[All releases and installation scripts](https://github.com/TimBooH/Passwort-Generator/releases/latest)

## Preview

![Original screenshot of PasswortGenerator running on Linux in Glass theme](assets/screenshots/passwort-generator-live.png)

*The screenshot shows an earlier version. Preview v0.27.0 uses Midnight Glass.*

## Features

- **Passwords:** 8–128 characters, profiles and advanced minimum digit/symbol and excluded-character rules.
- **Passphrases:** 4–10 words using independent German or English offline word lists, separators and optional two-digit number.
- **Midnight Glass** · Dark glass panels, violet switches, segmented strength meter and clipboard countdown ring.
- **Language:** Its own **Language** glass card in Settings; German/English still applies throughout the app and is saved.
- **Updates** · Starting with v0.26.0, the built-in updater requires SHA-256 and a Sigstore-signed manifest binding channel, version, file name, size and digest to the expected GitHub Actions workflow and branch. Older unsigned releases such as Stable v0.23.0 require separate installation. The local AppImage backup remains available.
- **Security profiles** · Under Settings → Security profiles, Standard, High and Maximum suggest 20, 32 or 64 characters and hide revealed secrets after 10, 5 or 3 seconds. Results expire after 1, 5, 15 or 30 minutes. Masked history keeps up to 20 entries for 15 minutes each. History is optional on High and off on Maximum.
- **Clipboard** · Choose 10, 15, 30, 60 or 120 seconds with a countdown. Existing settings are preserved. KDE and Windows receive privacy hints that other applications may ignore.
- **Usability:** keyboard shortcuts (Ctrl+G, Ctrl+Shift+C, Ctrl+H, Ctrl+1–4), session history, guided tour and saved window geometry. Navigation: Password → Update → Settings → Info.

Passwords are generated locally using Python `secrets`. They are not sent to a server or saved permanently.

## Installation

**Windows:** Download and run the installer. Administrator approval is required; the app is installed to `C:\Program Files\PasswortGenerator`. The installer is not digitally signed, so Windows SmartScreen may show a warning. [Windows signing policy (German)](CODE_SIGNING.md)

**Linux with application-menu entry:** Download `install.sh` from the [latest release](https://github.com/TimBooH/Passwort-Generator/releases/latest) and run it in your downloads folder:

```bash
bash install.sh
```

**Linux without installation:** Run the downloaded AppImage directly:

```bash
chmod +x PasswortGenerator-x86_64.AppImage
./PasswortGenerator-x86_64.AppImage
```

Updates are installed **only after confirmation**. A regular Linux menu installation keeps the previous AppImage as a backup. An internet connection is required for update checks, but not for password generation.

## Development

Built with **Python and PySide6 (Qt 6)**. Run and test locally:

```bash
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```

Windows installers and Linux AppImages are built using [GitHub Actions](https://github.com/TimBooH/Passwort-Generator/actions).

[Latest stable release](https://github.com/TimBooH/Passwort-Generator/releases/latest)
[Release notes](RELEASE_NOTES.md) · [Releases](https://github.com/TimBooH/Passwort-Generator/releases)

## License

The original project code in this revision is licensed under the [GNU GPL, version 3 only](LICENSE) (`GPL-3.0-only`). Third-party components, including the bundled fonts, retain their own licenses. The distribution includes the [license notices](NOTICE.txt).

*Made by Jon Bovi*
