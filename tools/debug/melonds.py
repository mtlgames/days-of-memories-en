"""Headless melonDS: runs the melonDS DS libretro core with scripted input, for bugs DeSmuME may hide (issue #1).

    python -X utf8 tools/debug/melonds.py ROM --core melondsds_libretro.dll --sav SAVE.dsv --out DIR
        [--order 2,3,4,5,7,8,6,2] [--frames 40000]

Boots cold, taps through the menus to DoM1's Continue (autosave, slot 9 of SAVE), then plays with real input only:
memory is read, never written. --order: map cursor to pick on each city map in turn, the last one repeated.
Logs MAP / PICK / RESUME / SCRIPT / TEXT lines like mapsearch.lua and ends with CREDITS, STUCK or END. Shots: PNGs in DIR.
The core is not in the repo (RetroArch's "Nintendo - DS (melonDS DS)"); it runs with its built-in BIOS.
The issue #1 save: a v1.0 DoM1 autosave from 7/30 15:00 on Athena's route, wound back to before the search with
save.py edit --game 1 --slot 9 --pc 300 --set 20=00 --set 2E=0000.
"""
import argparse
import ctypes as C
import struct
from pathlib import Path

from PIL import Image

B, DOWN_, LEFT_, UP_, RIGHT_, A = 0, 5, 6, 4, 7, 8  # libretro joypad ids
H_VM, H_MAP, H_TEXT, H_ROLL, H_FIELD, H_OV1 = 0x021D5554, 0x021D7B8C, 0x021D3928, 0x021C1C5C, 0x021CA0B0, 0x021C1D84
RESUME = 0x02028D22
KEYS = [RIGHT_, DOWN_, LEFT_, DOWN_, RIGHT_, UP_]
OPTIONS = {"melonds_console_mode": "ds", "melonds_boot_mode": "direct", "melonds_boot_directly": "enabled",
           "melonds_sysfile_mode": "builtin", "melonds_render_mode": "software", "melonds_show_cursor": "disabled",
           "melonds_touch_mode": "touch", "melonds_jit_enable": "disabled"}


class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class SystemInfo(C.Structure):
    _fields_ = [("name", C.c_char_p), ("version", C.c_char_p), ("ext", C.c_char_p), ("full", C.c_bool), ("noext", C.c_bool)]


class Core:
    def __init__(self, dll, rom, sav, tmp):
        self.lib, self.keys, self.touch, self.frame, self.pic, self.fmt = C.CDLL(str(dll)), set(), None, 0, None, 0
        self.dir = C.c_char_p(str(tmp).encode())
        self.vars = {k: C.create_string_buffer(v.encode()) for k, v in OPTIONS.items()}
        P = C.c_void_p
        self.cbs = [C.CFUNCTYPE(C.c_bool, C.c_uint, P)(self.env), C.CFUNCTYPE(None, P, C.c_uint, C.c_uint, C.c_size_t)(self.video),
                    C.CFUNCTYPE(None, C.c_int16, C.c_int16)(lambda a, b: None),
                    C.CFUNCTYPE(C.c_size_t, P, C.c_size_t)(lambda d, n: n), C.CFUNCTYPE(None)(lambda: None),
                    C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(self.input)]
        for name, cb in zip(("environment", "video_refresh", "audio_sample", "audio_sample_batch", "input_poll", "input_state"), self.cbs):
            getattr(self.lib, "retro_set_" + name)(cb)
        info = SystemInfo()
        self.lib.retro_get_system_info(C.byref(info))
        self.name = f"{info.name.decode()} {info.version.decode()}"
        self.lib.retro_init()
        self.rom = Path(rom).read_bytes()
        self.lib.retro_load_game.restype = C.c_bool
        game = GameInfo(str(Path(rom).resolve()).encode(), C.cast(C.c_char_p(self.rom), P), len(self.rom), None)
        if not self.lib.retro_load_game(C.byref(game)):
            raise SystemExit("the core refused the ROM")
        self.lib.retro_get_memory_data.restype, self.lib.retro_get_memory_size.restype = P, C.c_size_t
        size = self.lib.retro_get_memory_size(0)
        if size < 0x8000:  # melonDS's cart list says 64 KB; the game uses the first 32
            raise SystemExit(f"save memory is {size:#x} bytes, want 0x8000 or more")
        C.memmove(self.lib.retro_get_memory_data(0), Path(sav).read_bytes()[:0x8000], 0x8000)
        self.ram = self.lib.retro_get_memory_data(2)
        if not self.ram or self.lib.retro_get_memory_size(2) < 0x400000:
            raise SystemExit("no main RAM from the core")

    def env(self, cmd, data):
        cmd &= 0xFFFF
        if cmd in (9, 31):  # system / save directory
            C.cast(data, C.POINTER(C.c_char_p))[0] = self.dir
        elif cmd == 10:
            self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
        elif cmd == 15:  # GET_VARIABLE
            v = C.cast(data, C.POINTER(C.c_void_p))
            key = C.cast(v[0], C.c_char_p).value.decode()
            if key not in self.vars:
                v[1] = None
                return False
            v[1] = C.addressof(self.vars[key])
        elif cmd == 17:
            C.cast(data, C.POINTER(C.c_bool))[0] = False
        elif cmd == 52:
            C.cast(data, C.POINTER(C.c_uint))[0] = 2
        elif cmd in (67, 68):  # core options v2 (68: the US one first): take the defaults
            opts = C.cast(data, C.POINTER(C.c_void_p))
            if cmd == 68:
                opts = C.cast(opts[0], C.POINTER(C.c_void_p))
            d, i = C.cast(opts[1], C.POINTER(C.c_void_p)), 0
            while d[i]:
                key = C.cast(d[i], C.c_char_p).value.decode()
                if d[i + 262]:
                    self.vars.setdefault(key, C.create_string_buffer(C.cast(d[i + 262], C.c_char_p).value))
                i += 263
        elif cmd == 3:
            C.cast(data, C.POINTER(C.c_bool))[0] = True
        else:
            return False
        return True

    def video(self, data, w, h, pitch):
        if data:
            self.pic = (C.string_at(data, pitch * h), w, h, pitch)

    def input(self, port, device, index, id_):
        if port:
            return 0
        if device == 1:
            return sum(1 << k for k in self.keys) if id_ == 256 else int(id_ in self.keys)
        if device == 6 and self.touch and index == 0:  # pointer over the whole 256x384 picture
            x, y = self.touch
            return (int((x + .5) / 256 * 0xFFFE) - 0x7FFF, int((y + 192.5) / 384 * 0xFFFE) - 0x7FFF, 1, 1)[id_] if id_ < 4 else 0
        return 0

    def u8(self, a):
        return C.string_at(self.ram + (a & 0x3FFFFF), 1)[0]

    def u16(self, a):
        return struct.unpack("<H", C.string_at(self.ram + (a & 0x3FFFFF), 2))[0]

    def u32(self, a):
        return struct.unpack("<I", C.string_at(self.ram + (a & 0x3FFFFF), 4))[0]

    def task(self, h):
        return next((a for a in range(0x02028388, 0x02028A74, 0x40) if self.u32(a) == h), None)

    def step(self, n=1, keys=(), touch=None):
        self.keys, self.touch = set(keys), touch
        for _ in range(n):
            self.lib.retro_run()
            self.frame += 1
        self.keys, self.touch = set(), None

    def shot(self, path):
        data, w, h, pitch = self.pic
        mode = {0: "BGR;15", 1: "BGRX", 2: "BGR;16"}[self.fmt]
        Image.frombuffer("RGB", (w, h), data, "raw", mode, pitch, 1).save(path)


def play(c, order, frames, out, log):
    state = lambda: c.u8(0x020284E5) if c.u32(0x020284C8) == H_OV1 else -1
    def until(want, touch, limit=3000):
        end = c.frame + limit
        while state() not in want:
            c.step(6, touch=touch)
            c.step(54)
            if c.frame > end:
                c.shot(out / "end.png")
                raise SystemExit(f"menu: state {state()}, wanted {want}")
    until((5,), (128, 150))
    until((9,), (128, 150))
    c.step(60)
    c.step(6, touch=(64, 54))
    c.step(60)
    while state() == 9:
        c.step(6, [A])
        c.step(60)
    c.step(60)
    c.shot(out / "menu.png")
    while c.u32(0x020284C8) != H_FIELD:
        c.step(6, touch=(128, 117))
        c.step(90)
        if c.frame > 6000:
            raise SystemExit("Continue did not start the game")
    log(f"FIELD frame {c.frame}")
    maps = shots = still = tries = 0
    want = last = sid = None
    inmap = resumed = picked = False
    while c.frame < frames:
        c.step()
        if c.u32(0x020284C8) == H_ROLL:
            c.step(300)
            c.shot(out / "credits.png")
            return log(f"CREDITS frame {c.frame}")
        m = c.task(H_MAP)
        if m:
            still = 0
            if not inmap:
                inmap, picked, tries, maps, shots = True, False, 0, maps + 1, 0
                log(f"MAP {maps} frame {c.frame} resume {c.u16(RESUME):X}")
            goal = order[min(maps, len(order)) - 1]
            if c.u8(m + 0x20) == 9:
                if c.u8(m + 0x28) == goal:
                    if not picked:
                        picked = True
                        c.shot(out / f"map{maps}.png")
                        log(f"PICK {maps} cursor {goal}")
                    c.step(6, [A])
                    c.step(60)
                elif tries > 90:
                    c.shot(out / "end.png")
                    return log(f"STUCK map {maps}: cursor {goal} not offered")
                else:
                    c.step(5, [KEYS[tries // 3 % len(KEYS)]])
                    c.step(12)
                    tries += 1
            continue
        if inmap:
            inmap, resumed = False, True
        vm = c.task(H_VM)
        sub = vm and c.u32(vm + 0x14)
        ip = sub and c.u32(sub + 0x0C)
        still = still + 1 if not ip or c.u32(vm + 0x24) == last else 0
        if still > 1800:
            c.shot(out / "end.png")
            return log(f"STUCK frame {c.frame} pc {last or 0:X}: no progress for 1800 frames of A presses")
        if not ip:
            continue
        pc, op, nid = c.u32(vm + 0x24), c.u16(ip), c.u16(vm + 0x2C)
        if op == 0x1F:
            want = pc + 12
        if nid != sid:
            log(f"SCRIPT {nid:X} frame {c.frame}")
            sid = nid
        if resumed and c.u16(RESUME) == 0:
            log(f"RESUME {'ok' if pc == want else 'BAD'} got {pc:X} want {want or 0:X}")
            resumed = False
        if pc != last:
            last = pc
            if op == 0:
                log(f"TEXT {nid:X} {pc:X}")
            elif op > 0x2C:
                log(f"BADOP {op:04X} at {pc:X}")
        t = c.task(H_TEXT)
        drawn = t and c.u8(t + 0x24) == 1
        if maps and shots < 2 and drawn and op == 0 and still > 30:
            shots += 1
            c.shot(out / f"map{maps}_text{shots}.png")
        if (drawn or op == 1 or op > 0x2C or still > 300) and still > 40:
            c.step(4, [A])
            still += 3
            c.step(6)
    c.shot(out / "end.png")
    log(f"END frame {c.frame}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--core", required=True)
    ap.add_argument("--sav", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--order", default="2")
    ap.add_argument("--frames", type=int, default=40000)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "log.txt", "w", encoding="utf-8") as f:
        def log(s):
            print(s, file=f, flush=True)
        core = Core(Path(a.core).resolve(), a.rom, a.sav, a.out.resolve())
        log(core.name)
        play(core, [int(x) for x in a.order.split(",")], a.frames, a.out, log)
