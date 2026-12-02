# KNULLI Switch Home

[Français](README.md) · English

A Switch-inspired home menu for the **Anbernic RG40XX H**: a recent-games carousel, a full library and consistent settings pages.

<p align="center">
  <img src="docs/screenshots/rg40xx-h.jpg" alt="KNULLI Switch Home running on an RG40XX H, showing the games carousel and Settings and Power buttons" width="640">
</p>

*Photo of the personal setup that inspired this project.*

**0.1.0-rc1 is a release candidate.** The ARM64 frontend comes from a personally tested v7 build. The public font, avatar and original navigation sounds differ from that personal installation; a fresh physical installation of the complete public package still needs validation. No ROMs, BIOS files, game covers or Nintendo assets are bundled.

Supported target: **KNULLI Scarab 2026/05/11 00:09 on RG40XX H**, with the exact firmware image checked before installation. This is a native frontend modification plus a theme, not just a theme download.

The local assistant guides you through:

1. Install the optional frontend on the OS card. It extracts and retains the original executable from your own firmware; it never flashes the firmware image.
2. Install the theme on a separate, KNULLI-initialized game card. ROM paths and saves remain unchanged.
3. Reuse square artwork, explicitly fetch recognized covers from a 31-game catalogue, or drag in your own square image. Missing artwork does not block installation.
4. Restore from local backups if needed. Settings and artwork fields are merged back without overwriting later play statistics.

The **Mac Apple Silicon** desktop package is available in [release `0.1.0-rc1`](https://github.com/PaulGommard/knulli-switch-home/releases/tag/v0.1.0-rc1). Extract it and open **KNULLI Switch Home.app**. For other computers, use source mode:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python launch.py
```

Windows: use `py` to create the environment, then `.venv\Scripts\python.exe`. The Mac Apple Silicon desktop package includes Python and has been checked locally. Other platforms still need real-world validation. [View the local installation assistant](docs/screenshots/assistant.png).

[French installation guide](docs/INSTALLATION.md) · [Artwork](docs/ARTWORK.md) · [Compatibility](docs/COMPATIBILITY.md) · [Validation](docs/VALIDATION.md) · [Third-party credits](THIRD_PARTY.md)

Independent personal project. Nintendo, KNULLI and Anbernic are not affiliated. MIT tools, separately credited adapted theme and third-party assets.
