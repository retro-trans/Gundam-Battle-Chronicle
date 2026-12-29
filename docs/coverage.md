# Gundam Battle Chronicle English 0.8.0

First release for the Japanese PSP disc ULJS-00122, revision 1.02. The input ISO is 572,686,336 bytes with SHA-1 `a5fa1488329f3692af689f55ef8fbaef08259d2e`. The build checks the hash before making changes.

The current ISO is 575,457,280 bytes with SHA-1 `0dd327e0f0de4f23e36d424eee075e2b95c92475`. The patch verification tool decodes the delta against the original and checks the output hash against the build. See the changelog for the current hash.

## Translation inventory

| Resource | Translated | Scope |
| --- | ---: | --- |
| FES briefings | 416 | All extracted briefing strings |
| FES battle and training | 826 | One retained cue identifier at `ma_180.fes:32745` |
| CSV display names | 1,024 | 59 retained cutscene, camera, decoy and unused labels. The 3,648 column headings are metadata. |
| Executable strings | 2,563 | Campaign text, mission names, objectives, units, weapons, pilots, menus, terrain, rules, rewards, PSP save metadata and storage prompts |
| GIM textures | 618 | Includes 227 mission titles, four drill subtitles, 45 tutorial headings, battle notifications, menu choices, results, keyboard tabs, gallery labels, 42 portrait captions, two pilot stat panels, five strategy cards and their previews |
| Latin font | 1 | Four revised glyphs in the 10-pixel atlas |
| PMF movie | 1 | End credits, including cast, staff, producers and publisher card |
| Total | 5,449 | Individual records, including repeated phrases at distinct locations |

The local report `work/source/coverage.json` lists records by route prefix, retained IDs with reasons and outstanding candidates. The extractor reads 454 FES scripts and 304 CSV files. The FES pool offset, original CSV line and field offset, executable file offset or texture filename identifies each record. The English exports use original byte hashes to detect source changes. The glossary in `work/glossary/terms.json` includes provisional names. For the mission details panel, CL means clear, OV overcast, RN rain, FG fog and SN snow. AM, PM and NT denote daytime, evening and night.

## Verification and outstanding work

The build checks the source fingerprints, data bounds, newlines, executable string banks and copied resources. It reopens the ISO, compares resource bytes and checks the nested FSTS copies. The coverage tool follows FES operands and relocated executable pointers, compares CSV fields and inventories unchanged resources. These checks cover insertion. Accuracy, voice and proofreading still need scene-by-scene review for later routes, alternate dialogue and the provisional names.

The unresolved list includes 458 executable candidates, mostly binary data. The CP932 scan found no remaining referenced strings after classifying `BOOT:20ef2c` as the map table pointer to `DEFAULT_PARAM`.

The graphical inventory covers all 3,661 standalone GIM files. The 3,043 original textures include illustrations, 3D materials, icons, Japanese keyboard character grids, logos and the game's existing English subtitles. The four linear `nt_*.gim` textures are English team labels. The title and wallpaper graphics retain the official Japanese branding. The 14 PNG save images were also reviewed. Run `python tools/graphic_inventory.py` to recreate the 13 contact sheets and ID index in `work/ui/inventory`. The candidate count in `work/source/coverage.json` excludes the uncaptioned Yu Kajima portrait.

The Pilot Viewer uses 42 translated panels and one uncaptioned portrait, `vpe_yuu.gim`. The translated panels pair cropped pilot faces with clean mobile suit artwork from the disc. The visible quotations were translated from the original textures. The portraits cover portions of the Japanese lettering, so the English captions include fragments. A source list of the full quotations would help resolve the obscured lines.

The sampled frames in `work/ui/m_title.png` show English unit specifications. The new 96.6-second `m_ed.pmf` uses the original star field and an English scroll. The romanizations of some staff names are provisional. The first 59 frames are original. The encoder preserves the original AVC frame sizes using filler units and keeps every original audio sector, timestamp and packet boundary. FFmpeg decoded all 2,908 frames. A temporary test ISO routed the opening to the translated video for playback in headless PPSSPP. The actual test build uses the original opening. The translation is still in progress.

## Playtesting

The 0.8.0 release matches the verified 0.1.27 ISO. A fresh headless PPSSPP session reached the main menu and pilot creation. A separate session loaded a copy of a Federation save and reached the mission list and campaign menu. The local playtest report covers 0.1.21 and retests through 0.1.27.

The gallery test opened all five English strategy cards in 0.1.19. In 0.1.21 the Pilot Viewer showed the Amuro and Gaia panels, the wallpaper gallery displayed the corrected Set Clear thumbnail, and all five cards opened successfully. The remaining panels were checked in the decoded GIM previews. The campaign event and three music titles were checked in the rebuilt ISO. No campaign save was available at the event or with the corresponding music unlocked. Headless PPSSPP intermittently returned black frames or a null-address exception during startup. A fresh launch reached the gallery. The cause of the intermittent failure remains unconfirmed.

Build 0.1.18 displayed the translated stat labels during Zeon pilot selection and team confirmation. The Zeon campaign opening displayed both pilot names. Captures are indexed in `work/ui/layout.json`. The remaining credits and gallery uncertainties concern unreadable portions of the original artwork and unconfirmed staff name readings.

The headless frontend ran the Federation campaign from a fresh boot, continued an ordinary slot 1 save, entered Twilight Islands, displayed the briefing, opened GM tuning and reached combat and pause. Version 0.1.15 also opened the Pilot Viewer and War Record screens. Version 0.1.14 accepted a Latin pilot name and progressed from Move to Step in training. Early builds exercised new game setup and save creation. See `work/ui/layout.json` for captured screens and `docs/debug_tools.md` for the input sequence. Multiplayer sessions, campaign endings, all unlocks and physical PSP hardware remain untested. Late-game saves or a full playthrough are needed to check those screens.

## PSP compatibility

The patch uses the disc's BOOT.BIN as the basis for a plaintext PRX in the existing EBOOT.BIN allocation. It changes the draw and measurement hooks at file offsets 0xbd760 and 0xbd2ac, uses padding at 0x1d37a4 for the Latin font selection logic, and updates relocation entries. Four pointer-only pools stay within their original extents. The Latin atlas changes four glyphs in the original 2,400-byte allocation and the executable changes two punctuation spacing pairs in the table starting at 0x24c338. The archive rebuild extends fileset.dat and gundam.dat and updates ISO directory offsets. The final image grows by 2,770,944 bytes. The new allocation sizes, runtime memory requirements and PRX loading require hardware testing. A stock PSP expects a signed executable. This build targets PPSSPP.

The War Record name draw calls at 0x156ad8 and 0x156b38 use an 84-byte routine in the unused tail of the relocated string pool at 0x1cfe40. The builder checks that this area is empty before inserting the routine. The original call relocations are retained and the tail jump has a new type 4 relocation. The numeric fields use revised coordinates and glyph dimensions at their existing draw sites. The routine executes from the game's data segment in PPSSPP. Execution from that segment and the new relocation need physical PSP testing.

## Rebuilding

Use 64-bit Python with Pillow and NumPy, Windows Arial, Arial Bold and Times New Roman, FFmpeg with libx264 and xdelta3. Set `GBC_XDELTA` to the executable path if needed. Keep the original ISO under `work/output/Gundam Battle Chronicle (Japan).iso`. Run from the project root.

```powershell
python tools/extract.py --write
python tools/strip_jp.py
python tools/build.py
python tools/build.py --write
python tools/coverage.py --write
python tools/patch.py --write
```

The first build command checks the translation and planned archive size. The second writes the test ISO. The patch tool decodes the new delta into a temporary copy and compares hashes before keeping it. For a fresh checkout with only English exports, the build reads those exports directly. Use `strip_jp.py` before committing changes from bilingual working files. Keep Japanese script text in the ignored local tree.

[Character references](https://en.gundam-official.com/series/origin-movie-iii/character) · [Zeta Gundam names](https://en.wikipedia.org/wiki/Mobile_Suit_Zeta_Gundam) · [Pilot database](https://akurasu.net/wiki/Gundam_Battle_Universe/Pilot_Database)
