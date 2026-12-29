# Testing Gundam Battle Chronicle

Run commands from the project root in PowerShell with 64-bit Python 3.11 and Pillow. Keep the local PPSSPP Libretro core at `work/emulator/headless/ppsspp_libretro.dll` and PPSSPP assets under `work/emulator/headless/system/PPSSPP`. The frontend can copy assets from `work/emulator/ppsspp/assets` on first launch. The tested DLL has SHA-256 `85930289AA8EEB1E4672357AD4482B185AE1BCF059F6C42DCFA4DE2DBE254980`.

## Headless PPSSPP

Use the software renderer for windowless tests. Audio callbacks discard all samples. The frontend uses its own save directory under `work/emulator/headless/save`. The following sequence uses the existing test save in slot 1 and selects the first Federation mission.

```powershell
python tools/headless.py work/output/GBC-en-0.1.27.iso 1445 start 100 start 120 circle 60 right 25 circle 90 circle 310 r 100 circle 80 '@map' circle 200 '@briefing' cross 140 circle 70 '@equipment' circle 60 '@tuning'
python tools/headless.py work/output/GBC-en-0.1.27.iso 1445 start 100 start 120 down 40 down 40 circle 80 down 40 circle 160 '@amuro' right 70 '@gaia'
python tools/headless.py work/output/GBC-en-0.1.27.iso 1445 start 100 start 120 down 40 down 40 circle 80 down 40 down 40 circle 180 '@wallpapers' down 45 circle 110 '@ann' cross 70 down 60 circle 120 '@ann2'
```

A number advances that many emulated frames. A button press lasts eight frames by default, followed by six released frames. Use `up:30` for a longer press. Quote `'@name'` to capture the current frame to a timestamped PNG in `work/ui`. Use `save=name` and `load=name` for snapshots in `work/emulator/states`. Use a fresh boot with an in-game save after changing builds since a snapshot also restores old executable memory. The early black captures tagged v0111setup, v0111tune and v0111tune2 came from a failed navigation attempt. The subsequent v0111setupA, v0111equipA and v0111tuneA captures show the intended screens.

For scripted inspection, import `Headless` from `tools/headless.py` with `tools` on the Python module path. Call `run(frames, button)`, `read(address, size)`, `write(address, bytes)` and `shot(label)`. Call `close()` in a finally block. The memory interface uses PSP RAM addresses starting at 0x08000000.

## Desktop debugger

The optional fallback uses PPSSPP Windows 1.20.4 with websockets, psutil and pywin32. It launches a local copy with audio disabled and volume set to zero. The debugger listens on loopback port 54222 by default. Set `GBC_DEBUG_PORT` to change it. The desktop session has a separate memory stick.

```powershell
python tools/debug.py start work/output/GBC-en-0.1.27.iso
python tools/debug.py game.status
python tools/debug.py press start
python tools/debug.py shot menu
python tools/debug.py cpu.breakpoint.list
python tools/debug.py stop
```

The client accepts debugger event names and a JSON object of arguments. The `reset` command removes breakpoints and resumes execution. Desktop captures use PrintWindow because the GPU debugger did not reliably return frames during testing.

## Inspecting a translation

```powershell
python tools/inspect_record.py BOOT:20c750
python tools/inspect_record.py tm_ma_010.gim
python tools/coverage.py --write
```

The inspection tool prints the active ISO location. For a relocated executable string, it follows the pointer. For a script, use the resource name and original string offset from the English JSON. The coverage report lists untranslated candidates by ID.

[PPSSPP Libretro frontend source](https://github.com/hrydgard/ppsspp/blob/v1.20.4/libretro/libretro.cpp)
