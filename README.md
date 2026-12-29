# Gundam Battle Chronicle — translation project

An English fan translation of *Gundam Battle Chronicle* for PlayStation Portable. The build targets the Japanese PSP disc **ULJS-00122, revision 1.02**.

## Contribute

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) to help proofread dialogue, check names or playtest missions. For a bug report, include the build number, faction, mission and a screenshot showing the problem.

## Play it

The first patch is still in testing. There is no downloadable release yet. You can build **0.1.27** locally with the tools in this repository. It covers menus, campaign briefings, battle dialogue, training, unit and weapon names, gallery captions and the end credits.

### Apply

Use your own uncompressed ISO. The builder checks the original SHA-1 before making changes.

| Disc | Original ISO size | Original ISO SHA-1 | Local patch |
| --- | ---: | --- | --- |
| Japan, ULJS-00122 v1.02 | 572,686,336 bytes | `a5fa1488329f3692af689f55ef8fbaef08259d2e` | `GBC-en-0.1.27.xdelta` |

After [building the patch](docs/translation.md), run this from the repository root to apply it to a separate file.

```powershell
xdelta3 -d -s "work/output/Gundam Battle Chronicle (Japan).iso" "work/output/GBC-en-0.1.27.xdelta" "GBC-en-0.1.27.iso"
Get-FileHash -Algorithm SHA1 GBC-en-0.1.27.iso
```

The reference test ISO is 575,457,280 bytes with SHA-1 `0dd327e0f0de4f23e36d424eee075e2b95c92475`. The patch tool also checks each new delta against the ISO built on your machine.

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

Build 0.1.27 verifies **5,449 translated records**, including 416 briefing lines, 826 battle and training lines and 618 graphics. The original Japanese branding remains on the title and wallpapers. Some Pilot Viewer captions are fragments because the portraits obscure parts of the original text.

The headless PPSSPP playtest cleared Twilight Islands, Belfast in the Rain and Desert Lightning on 0.1.21. The 0.1.27 retest checked every main and campaign menu selection. Later routes, alternate dialogue and provisional names still need proofreading. Multiplayer, campaign endings and physical PSP compatibility remain untested.

See the [changelog](docs/CHANGELOG.md) for individual fixes.
