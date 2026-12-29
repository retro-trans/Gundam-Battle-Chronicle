# Changelog

All 0.1.x builds below are local tests. Each xdelta was decoded against the original disc and compared with the built ISO.

## 0.8.0 - 2026-12-29
- First English release for the Japanese PSP disc ULJS-00122 v1.02. The rebuilt ISO matches 0.1.27 byte for byte.
- Verified 5,449 translated records and tested the main menu, pilot creation, campaign save loading and mission selection in muted headless PPSSPP.
- Registered the disc for Retro Trans Automatic. The full patch produces a 575,457,280-byte ISO with SHA-256 `f18e76c119dc4906d79b15656063895ad3152b533dc90acac5134253f7a289f1`.

## 0.1.27 - 2026-12-29
- Centered the five main menu labels on the 29-pixel row spacing, accounting for the outline, shadow and selected artwork.
- Centered the six campaign menu labels within the visible button faces. Checked every selection in headless PPSSPP.
- Verified 5,449 records and the 8,353,342-byte xdelta against ISO SHA-1 `0dd327e0f0de4f23e36d424eee075e2b95c92475`.

## 0.1.26 - 2026-12-29
- Changed the main menu label to VS & Co-op and matched its size in the highlighted and inactive states.
- Set all six campaign menu choices to 13 pixels and centered the labels over their respective buttons.
- Widened the War Record unit and pilot names and adjusted the score and time columns. Long names use a smaller width to leave room for adjacent fields.
- Reopened the three-mission save in headless PPSSPP and checked the campaign list, selection, neighboring tabs and return to the menu. Verified the 8,353,510-byte xdelta against ISO SHA-1 `2a7ca77a6cde4df507da240c253a2fcb274e3204`.

## 0.1.25 - 2026-12-29
- Restored the missing question mark and exclamation mark in the Latin font. Redrew V and v to distinguish them from U, and adjusted punctuation spacing in the executable.
- Matched pilot stat names across creation, save slots, setup and results. Reduced the size of the result and record headings to fit their bars.
- Reflowed the versus help and the Zeon opening. Shortened 53 long combat name entries using initials or surnames to give the HUD timer more space.
- Replayed the affected screens in headless PPSSPP, including a rank S clear of Twilight Islands. Verified 5,449 records and the 8,353,608-byte xdelta against ISO SHA-1 `d96b937c4cd7e413872da9b77d412e376743bb43`.

## 0.1.24 - 2026-12-29
- Shortened Charlotte Hepner's target label to C. Hepner in Twilight Islands so the mission timer leaves the name visible.
- Verified 5,448 translation records and the 8,353,759-byte xdelta round trip against ISO SHA-1 `4bae51c4d2857f4a30077a54bc9295e936a5ea8d`.

## 0.1.23 - 2026-12-29
- Shortened Anavel Gato's biography and six other long Pilot Viewer descriptions. Matched Anne Friberg's name across operator selection, the strategy cards and the credits.
- Adjusted letter spacing across the two halves of each operation banner. Rebuilt the strategy card previews with the corrected names.
- Verified 5,448 records, including all 618 graphics. The 8,353,766-byte patch reproduced ISO SHA-1 `7ae8e097b86232833de0941ebc4a621aafda8f4c`.

## 0.1.22 - 2026-12-29
- Corrected the four drill subtitles, centered the campaign and results menu choices and changed the enemy arrival message to “Contact!”
- Relettered the shared operation banners for mission start, success and failure. Shortened Gerhart Schmeisser's combat label in Twilight Islands to keep it clear of the timer.
- Verified 5,448 records, including 618 graphics. The 8,354,366-byte patch reproduced ISO SHA-1 `a7557f54a0814c600817bb4059b1e5316c61c99d`.
- Recorded the headless playtest in `work/playtests/gbc-20261229-01`.

## 0.1.21 - 2026-12-29
- Translated the three remaining Japanese music titles in `gbgm31.gim`, `gbgm32.gim` and `gbgm33.gim`. Verified each of the 614 translated graphics by regenerating the bytes from the source and comparing them with the ISO.
- Added a full GIM inventory with contact sheets. Reviewed 3,661 standalone textures, including linear and 32-bit images.
- Verified 5,444 translated records. The 8,354,474-byte patch reproduced ISO SHA-1 `f88450766ffaf627eef1e388bc871bdb4fc913e9`.

## 0.1.20 - 2026-12-29
- Relettered the handwritten maintenance notice in `2d_cam_event_05.gim` and corrected the Set Clear thumbnail in `set_01.gim`.
- Verified the 8,353,950-byte patch and ISO SHA-1 `d7ffb72c82ce11b9659a2efedf66e162ee1faf79`.

## 0.1.19 - 2026-12-29
- Rebuilt 42 Pilot Viewer pages using the original pilot faces and clean mobile suit graphics from the disc. Replaced the Japanese lettering behind the portraits with English captions.
- Translated five illustrated strategy cards and rebuilt their five gallery previews. Checked all five in headless PPSSPP.
- Verified the 8,315,335-byte patch and ISO SHA-1 `b9a7770a02f8bfaaf9a3adb915827e1c76e9ede4`.

## 0.1.18 - 2026-12-29
- Translated the seven pilot stats on both the character selection and team confirmation panels. Checked both screens and the Zeon campaign opening in headless PPSSPP.
- Verified 5,429 records, 1,153 archive files and 1,278 bundled copies. The 8,283,926-byte patch reproduced the ISO with SHA-1 `9e7bbb88eccbdd758c92d41a747c1086cf67ab85`.

## 0.1.17 - 2026-12-29
- Verified the 8,275,820-byte patch and ISO SHA-1 `abdc40c0f8ab6ace283b0febcf17a372da12d701`.
- Moved Pilot Viewer captions clear of the nameplate and wrapped long quotations within the available width.
- Translated nine UTF-8 strings for PSP save metadata, Memory Stick status and save confirmation.
- Identified `BOOT:20ef2c` as a map table pointer to DEFAULT_PARAM. Classified keyboard character tables and the uncaptioned Yu Kajima portrait in the coverage report.

## 0.1.16 - 2026-12-29
- Translated visible quotations in 42 Pilot Viewer textures and the cast, staff and publisher credits in `m_ed.pmf`.
- Preserved the 2,908-frame movie's original sector layout, timestamps, audio packets and file size. Verified playback in headless PPSSPP using a temporary test image that redirected the opening movie to the ending.
- Checked 5,418 records and 1,275 bundled copies. Verified the 8,401,151-byte patch and ISO SHA-1 `c0c17b627a59f146f27b1f9ca92980297309e640`.
- Observed a caption collision with the pilot nameplate in the gallery.

## 0.1.15
- Added 41 textures for the gallery, statistics, automatic selection and out-of-bounds warning. Verified 5,375 translations in 1,109 archive files and 1,233 bundled copies.
- Checked pilot profiles, records, briefing, tuning, combat and pause in headless PPSSPP. Confirmed the enemy arrival alert and out-of-bounds warning in battle. The Pilot Viewer artwork contains Japanese quotations behind the portraits.
- Inspected both PMF videos. The end credits contain Japanese text rendered into the video.
- Verified the 5,199,358-byte patch against the original ISO. The decoded image has SHA-1 `b3c64e8be24b280fa1b8d64df48187fa4cb32486`.

## 0.1.14
- Translated 68 battle notification graphics and nine name-entry controls. Reworded English alert headings and kept the matching color for each type of notification.
- Added duplicate record detection to the builder. Verified 5,334 entries, 1,068 changed archive files and 1,231 bundled copies.
- Tested the Latin keyboard, campaign save selection, briefing, tuning, combat and pause in headless PPSSPP. The new weather and time labels fit the mission details panel.
- Verified the 5,182,219-byte xdelta against the original ISO. The decoded ISO has SHA-1 `07adbf1d76c6264a0d4536b02954339159cc3eba`.

## 0.1.13
- Translated all 45 tutorial headings, campaign and multiplayer results, war record labels, auto-selection panels, EXAM activation and additional battle messages.
- Read the GIM pixel offset from the header for textures with extended metadata. Preserved alert colors and shortened weather and time values on mission select.

## 0.1.12
- Added 904 executable entries for pilot names and profiles, ranks, map names and descriptions, multiplayer rules, control settings, gallery, unlocks and battle objects.
- Allowed in-place strings to use verified zero padding up to the next four-byte boundary. Added support for messages immediately following numeric fields.
- Tested the first Federation mission, GM tuning, live combat, pause and training in headless PPSSPP. The mission details screen showed collisions between weather and time values and neighboring headings.

## 0.1.11
- Added the remaining 244 unit descriptions. Verified the GM equipment panel and Twilight Islands briefing with a fresh headless boot.

## 0.1.10
- Added mobile suit names and the first 48 unit descriptions. Checked battle HUD and tuning screens.

## 0.1.9
- Added weapon names and adjusted equipment labels. Checked the GM loadout.

## 0.1.8
- Extended the executable translation to sortie setup, tuning and equipment descriptions.

## 0.1.7
- Added battle alerts, sortie banners and confirmation graphics. Checked the live HUD and pause screen.

## 0.1.6
- Added save, pause, pilot aptitude and multiplayer menu labels. Tested the first mission launch.

## 0.1.5
- Replaced 227 mission title textures and updated mission selection text. Checked titles against briefing headings.

## 0.1.4
- Added mission names, objectives and campaign narrative text. Checked mission selection and briefing transitions.

## 0.1.3
- Extended script coverage to 416 briefing entries and 826 battle and tutorial entries. Added 1,024 CSV display names. Tested saving and continuing a campaign.

## 0.1.2
- Added proportional Latin text rendering and matching width measurements. Translated the active menu and character creation panels.
- Added a windowless PPSSPP Libretro frontend with frame-based input, silent audio, screenshots, memory inspection and save states.

## 0.1.1
- Added archive extraction and rebuilding, source hashes, English-only exports and xdelta verification. Translated the initial mission and training scripts and 29 menu graphics. Tested the early campaign in desktop PPSSPP.

## 0.1.0 - 2026-12-28
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Identified the Japanese PSP edition of Gundam Battle Chronicle (ULJS-00122).
- Verified ISO: UMD_DATA.BIN serial ULJS-00122, disc version 1.02; size 572,686,336 bytes.
- Recorded hashes: MD5 8f5c5ac509a65942cca01c098f33190c / SHA1 a5fa1488329f3692af689f55ef8fbaef08259d2e / CRC32 2c65c4a9.
- Kept the original disc image and archive in the local output directory.
