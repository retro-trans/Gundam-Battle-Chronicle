"""Windowless PPSSPP Libretro frontend with frame-based input and capture."""
import ctypes as ct
from pathlib import Path
import shutil
import sys
import time

from PIL import Image
from archive import WORK

ROOT = WORK / "emulator/headless"
BUTTONS = dict(cross=0, square=1, select=2, start=3, up=4, down=5, left=6,
               right=7, circle=8, triangle=9, l=10, r=11)
PTR = ct.c_void_p
UINT = ct.c_uint
TEXT = ct.c_char_p


class GameInfo(ct.Structure):
    _fields_ = [("path", TEXT), ("data", PTR), ("size", ct.c_size_t), ("meta", TEXT)]


class Variable(ct.Structure):
    _fields_ = [("key", TEXT), ("value", TEXT)]


class Headless:
    def __init__(self, image):
        self.core = core = ct.CDLL(str(ROOT / "ppsspp_libretro.dll"))
        self.frame = None
        self.buttons = 0
        self.config = {b"ppsspp_backend": b"none", b"ppsspp_software_rendering": b"enabled",
                       b"ppsspp_cpu_core": b"JIT", b"ppsspp_internal_resolution": b"480x272",
                       b"ppsspp_frameskip": b"0"}
        self.paths = {9: bytes(ROOT / "system"), 31: bytes(ROOT / "save")}
        for path in self.paths.values():
            Path(path.decode()).mkdir(exist_ok=True)
        assets = ROOT / "system/PPSSPP"
        if not assets.exists():
            shutil.copytree(WORK / "emulator/ppsspp/assets", assets)
        self.callbacks = [
            ("environment", ct.CFUNCTYPE(ct.c_bool, UINT, PTR)(self.environment)),
            ("video_refresh", ct.CFUNCTYPE(None, PTR, UINT, UINT, ct.c_size_t)(self.video)),
            ("input_poll", ct.CFUNCTYPE(None)(lambda: None)),
            ("input_state", ct.CFUNCTYPE(ct.c_int16, UINT, UINT, UINT, UINT)(self.input)),
            ("audio_sample", ct.CFUNCTYPE(None, ct.c_int16, ct.c_int16)(lambda *_: None)),
            ("audio_sample_batch", ct.CFUNCTYPE(ct.c_size_t, PTR, ct.c_size_t)(lambda _, n: n)),
        ]
        for name, fn in self.callbacks:
            getattr(core, "retro_set_"+name)(fn)
        core.retro_init()
        info = GameInfo(bytes(Path(image).resolve()), None, 0, None)
        core.retro_load_game.restype = ct.c_bool
        if not core.retro_load_game(ct.byref(info)):
            raise RuntimeError("PPSSPP failed to load the image")
        core.retro_get_memory_data.restype = PTR
        core.retro_get_memory_size.restype = ct.c_size_t
        core.retro_serialize_size.restype = ct.c_size_t
        core.retro_serialize.argtypes = core.retro_unserialize.argtypes = (PTR, ct.c_size_t)
        core.retro_serialize.restype = core.retro_unserialize.restype = ct.c_bool
        self.run(5)

    def memory(self, address, size):
        offset = address - 0x08000000
        if not 0 <= offset <= self.core.retro_get_memory_size(2)-size:
            raise ValueError(hex(address))
        return self.core.retro_get_memory_data(2) + offset

    def read(self, address, size):
        return ct.string_at(self.memory(address, size), size)

    def write(self, address, data):
        ct.memmove(self.memory(address, len(data)), data, len(data))

    def state(self, name, save):
        path = WORK / "emulator/states" / (name+".state")
        path.parent.mkdir(exist_ok=True)
        if save:
            buf = ct.create_string_buffer(self.core.retro_serialize_size())
            if not self.core.retro_serialize(buf, len(buf)):
                raise RuntimeError("State capture failed")
            path.write_bytes(buf.raw)
        else:
            buf = path.read_bytes()
            if not self.core.retro_unserialize(buf, len(buf)):
                raise RuntimeError("State restore failed")

    def environment(self, command, data):
        if command in self.paths:
            ct.cast(data, ct.POINTER(TEXT))[0] = self.paths[command]
            return True
        if command == 15:
            option = Variable.from_address(data)
            option.value = self.config.get(option.key)
            return option.value is not None
        if command == 10:
            return UINT.from_address(data).value == 1
        if command in (3, 17, 51):
            ct.c_bool.from_address(data).value = command == 3
            return True
        if command == 56:
            UINT.from_address(data).value = 0
            return True
        return command in (1, 6, 8, 11, 16, 18, 32, 37)

    def video(self, data, width, height, pitch):
        if data and width and height:
            self.frame = Image.frombytes("RGB", (width, height), ct.string_at(data, pitch*height),
                                         "raw", "BGRX", pitch, 1)

    def input(self, port, device, index, button):
        if port or device != 1:
            return 0
        return self.buttons if button == 256 else (self.buttons >> button) & 1

    def run(self, frames, button=None):
        self.buttons = 1 << BUTTONS[button] if button else 0
        for _ in range(frames):
            self.core.retro_run()
        self.buttons = 0

    def shot(self, label):
        path = WORK / "ui" / f"{time.time_ns()}_{label}.png"
        self.frame.save(path)
        print(path, flush=True)

    def close(self):
        self.core.retro_unload_game()
        self.core.retro_deinit()


if __name__ == "__main__":
    game = Headless(sys.argv[1])
    try:
        for command in sys.argv[2:]:
            if command.startswith("@"):
                game.shot(command[1:])
            elif command.startswith(("save=", "load=")):
                game.state(command.split("=")[1], command.startswith("save="))
            elif command.isdecimal():
                game.run(int(command))
            else:
                button, _, duration = command.partition(":")
                game.run(int(duration or 8), button)
                game.run(6)
    finally:
        game.close()
