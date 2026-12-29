# Gundam Battle Chronicle — translation project

An English fan translation of *Gundam Battle Chronicle* for PlayStation Portable. The build targets the Japanese PSP disc **ULJS-00122, revision 1.02**.

## Contribute

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) to help proofread dialogue, check names or playtest missions. For a bug report, include the build number, faction, mission and a screenshot showing the problem.

## Play it

The [English patch v0.8.0](https://github.com/retro-trans/Gundam-Battle-Chronicle/releases/tag/v0.8.0) covers menus, campaign briefings, battle dialogue, training, unit and weapon names, gallery captions and the end credits.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), open **Automatic**, refresh the catalog and select your original uncompressed ISO. Choose **Latest** and save the result to a new ISO. Back up your saves first.

| Disc | Original ISO size | Original ISO SHA-256 | Full patch |
| --- | ---: | --- | --- |
| Japan, ULJS-00122 v1.02 | 572,686,336 bytes | `c0f83e00e52c2c4e830410cb32a71783b8d7aae605e5abd5ebb2c2f98ad4e4a9` | [GBC-en-0.8.0.xdelta](https://github.com/retro-trans/Gundam-Battle-Chronicle/releases/download/v0.8.0/GBC-en-0.8.0.xdelta) |

For manual patching, download the full patch and check it against `SHA256SUMS.txt` from the release. Run xdelta3 in the directory containing the original ISO and patch.

```powershell
xdelta3 -d -s "Gundam Battle Chronicle (Japan).iso" GBC-en-0.8.0.xdelta GBC-en-0.8.0.iso
Get-FileHash -Algorithm SHA256 GBC-en-0.8.0.iso
```

The English ISO is 575,457,280 bytes with SHA-256 `f18e76c119dc4906d79b15656063895ad3152b533dc90acac5134253f7a289f1`.

Load the patched ISO in PPSSPP. Use in-game saves between builds because emulator snapshots restore the previous executable. The [compatibility notes](docs/coverage.md#psp-compatibility) explain the changes that need physical PSP testing.

## Check the translation

```powershell
python tools/coverage.py --write
python tools/inspect_record.py ma_001.fes:31642
python tools/graphic_inventory.py
```

The coverage report checks the rebuilt script pointers, display names, graphics and credits. The second command traces a mission objective to the text the game reads. The inventory creates contact sheets and a texture index in `work/ui/inventory/`. For screenshots in context, follow the [headless PPSSPP guide](docs/debug_tools.md).

## Translate it

Follow the [editing and build guide](docs/translation.md) to prepare the original ISO and review the English text. Run the extraction, edit the `en` fields in the [English files](work/translation/en/), then build and verify.

```powershell
python tools/extract.py --write
# Edit the English records here.
python tools/build.py --write
python tools/coverage.py --write
python tools/patch.py --write
```

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en/](work/translation/en/) | English dialogue, names, menus, graphics and credits |
| [work/glossary/terms.json](work/glossary/terms.json) | Names, terminology and references |
| [tools/](tools/) | Disc extraction, text and graphics editing, rebuilding, verification and debugging |
| [docs/coverage.md](docs/coverage.md) | Translation inventory, test results and hardware notes |
| [docs/debug_tools.md](docs/debug_tools.md) | Emulator setup, input sequences and record inspection |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | Changes by test build |

## Using these tools

Use 64-bit Python 3.11 on Windows with Arial, Arial Bold, Arial Bold Italic and Times New Roman installed. Install Pillow and NumPy with `python -m pip install Pillow numpy`. Put FFmpeg with libx264 and xdelta3 on PATH. The [guide](docs/translation.md) lists the local directories and explains how to check edits before writing an ISO.

## Do not sell this

Players supply their own copy of the game. Noncommercial forks and further translations are welcome with credit. The [license](LICENSE.md) covers the tools under PolyForm Noncommercial 1.0.0 and the translation, glossary, documentation and original patch work under CC BY-NC 4.0.

## Credits

- **pow** — project lead
- **retro-trans/Elminage-II** — editorial and debugging guides used to start the project
- **OpenAI Codex** — assistance with translation, tooling and playtesting
- **PPSSPP and Libretro** — emulator and headless testing
- **Pillow, NumPy, FFmpeg, x264 and xdelta3** — graphics, credits video and patch creation
- **Arial and Times New Roman** — fonts used to render English labels and credits

The [coverage notes](docs/coverage.md) link to the character and pilot references used for names.

## Status

Build 0.8.0 verifies **5,449 translated records**, including 416 briefing lines, 826 battle and training lines and 618 graphics. The original Japanese branding remains on the title and wallpapers. Some Pilot Viewer captions are fragments because the portraits obscure parts of the original text.

The headless PPSSPP playtest cleared Twilight Islands, Belfast in the Rain and Desert Lightning on 0.1.21. The 0.1.27 retest checked every main and campaign menu selection. Version 0.8.0 reached pilot creation and loaded a campaign save. Later routes, alternate dialogue and provisional names still need proofreading. Multiplayer, campaign endings and physical PSP compatibility remain untested.

See the [changelog](docs/CHANGELOG.md) for individual fixes.
