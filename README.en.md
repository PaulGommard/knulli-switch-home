# KNULLI Switch Home

A Switch-inspired home menu for the **Anbernic RG40XX H**: a recent-games carousel, a full library and consistent settings pages.

**0.1.0-rc1 is a release candidate.** The ARM64 frontend comes from a personally tested v7 build. The public font, avatar and original navigation sounds differ from that personal installation; a fresh physical installation of the complete public package still needs validation. No ROMs, BIOS files, game covers or Nintendo assets are bundled.

Supported target: **KNULLI Scarab 2026/05/11 00:09 on RG40XX H**, with the exact firmware image checked before installation. This is a native frontend modification plus a theme, not just a theme download.

The local assistant guides you through:

1. Install the optional frontend on the OS card. It extracts and retains the original executable from your own firmware; it never flashes the firmware image.
2. Install the theme on a separate, KNULLI-initialized game card. ROM paths and saves remain unchanged.
3. Reuse square artwork, explicitly fetch recognized covers from a 31-game catalogue, or drag in your own square image. Missing artwork does not block installation.
4. Restore from local backups if needed. Settings and artwork fields are merged back without overwriting later play statistics.

Download desktop packages from [Releases](https://github.com/PaulGommard/knulli-switch-home/releases) when available. Until the first release is published, use source mode:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python launch.py
```

Windows: use `py` to create the environment, then `.venv\Scripts\python.exe`. Packaged apps include Python. macOS is checked locally; Windows and Linux builds require their respective CI runners and further real-world validation.

[French installation guide](docs/INSTALLATION.md) · [Artwork](docs/ARTWORK.md) · [Compatibility](docs/COMPATIBILITY.md) · [Validation](docs/VALIDATION.md) · [Third-party credits](THIRD_PARTY.md)

Independent personal project. Nintendo, KNULLI and Anbernic are not affiliated. MIT tools, separately credited adapted theme and third-party assets.
