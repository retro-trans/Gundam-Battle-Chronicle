# Editing and building Gundam Battle Chronicle

Run the commands from the repository root in PowerShell. Use 64-bit Python 3.11 with Pillow and NumPy, the Windows fonts listed in the [README](../README.md), FFmpeg with libx264 and xdelta3. If xdelta3 is outside PATH, set `GBC_XDELTA` to its executable path.

## Prepare the original disc

```powershell
python -m pip install Pillow numpy
New-Item -ItemType Directory -Force -Path work/output,work/ui
```

Place your Japanese ULJS-00122 v1.02 ISO at `work/output/Gundam Battle Chronicle (Japan).iso`. Run `python tools/extract.py --write` to check the disc and create the resource inventory and script records under `work/source/`. This directory contains original game data and stays local.

## Edit the English text

Match an ID in `work/source/records.json` to the entry in `work/translation/en/fes.en.json` for dialogue and briefings or `csv.en.json` for display names. The ID identifies the resource and original offset. For an executable string, look up the `BOOT:` ID in `boot.en.json`. After the first build, the coverage tool also writes local executable references to `work/source/boot.json`.

Change only the `en` value. Preserve the ID, source hash and any graphics style. For script and executable strings, use ASCII and preserve line breaks and placeholders such as `%s`. Check spelling against the [glossary](../work/glossary/terms.json). Read the surrounding dialogue for accuracy, revise for clarity and character voice, then proofread the final text in context.

If you maintain local bilingual `csv.json` or `fes.json` files, edit those files and run `python tools/strip_jp.py` to regenerate their English copies. This replaces the matching exports. In a fresh checkout, edit the English copies directly. Commit only the English exports from the translation directory.

## Build and verify

```powershell
python tools/build.py
python tools/build.py --write
python tools/coverage.py --write
python tools/patch.py --write
```

The first command checks the planned changes. The second renders the credits, rebuilds the archives and checks the written ISO. The coverage report in `work/source/coverage.json` lists verified records, retained labels and pending candidates. The patch command decodes the delta in a temporary directory and compares the output with the new ISO before saving the patch in `work/output/`.

Check the edited line with `python tools/inspect_record.py ma_001.fes:31642` or substitute your record ID. Use the [emulator guide](debug_tools.md) to check line breaks, clipping and alignment in play. Keep the ISO, patches, original script files, screenshots and saves in the ignored local directories.
