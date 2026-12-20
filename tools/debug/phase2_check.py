"""Phase 2 (debug tool) check: exits 0 only when every part of the done-when holds.

    python -X utf8 tools/debug/phase2_check.py [--rom ROM] [--jobs 10] [--resume]

1. tools/debug/scenes.tsv is what gen_scenes.py writes for this ROM (every script + the menu scenes).
2. scene_states.py regen of the whole scene list from cold boots into work/states (each with its proof shot).
3. save.py selftest; edited saves (names, resume PC, Extra unlock) built from the autosave the game wrote at new game
   in each field_domN run, one set per game, into work/saves/ (saves stay out of git).
4. The edited saves boot through Continue to the field (--sav-cases, one pass per game, --resume skips the scenes).
5. The string viewer (warp.lua VIEW=1) shows records 1..5 of dom2Athena_L01, each at the offset the walker expects,
   and a jump scene (<script>@<offset>) is in the list above.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skill import SKILL  # noqa: E402

import ndspy.rom  # noqa: E402

from mes_records import load, records  # noqa: E402

PY = [sys.executable, '-X', 'utf8']
FIRST_SCRIPT = {1: 'dom1OP_0701_1', 2: 'dom2OP_0701_1', 3: 'dom3OP_0701'}  # what each base save resumes
FIELD_FLAG = '0x020284C8=0xB0'  # field scene task handler 0x021CA0B0


def run(cmd, log=None):
    print('>', ' '.join(cmd), flush=True)
    if log:
        with open(log, 'w', encoding='utf-8') as f:
            rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
        print(open(log, encoding='utf-8', errors='replace').read()[-1500:])
        return rc
    return subprocess.call(cmd)


def route_str(path):
    steps = []
    for line in open(path, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if line:
            steps.append(line)
    return ';'.join(steps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', default='rom/Days of Memories (Japan).nds')
    ap.add_argument('--jobs', type=int, default=10)
    ap.add_argument('--resume', action='store_true', help='keep scene states newer than the ROM')
    a = ap.parse_args()
    fails = []
    os.makedirs('work/re', exist_ok=True)

    # 1. scene list current
    tmp = 'work/re/scenes_check.tsv'
    if run(PY + ['tools/debug/gen_scenes.py', '--rom', a.rom, '--out', tmp]) or \
            open(tmp, encoding='utf-8').read() != open('tools/debug/scenes.tsv', encoding='utf-8').read():
        fails.append('tools/debug/scenes.tsv is stale: run tools/debug/gen_scenes.py')
    scenes = open('tools/debug/scenes.tsv', encoding='utf-8').read()
    if not re.search(r'^dom\d\w+@[0-9A-F]+\t', scenes, re.M):
        fails.append('no <script>@<offset> jump scene in scenes.tsv')

    # 2. every scene from a cold boot
    ss = PY + [os.path.join(SKILL, 'scripts', 'scene_states.py'), 'regen', 'tools/debug/scenes.tsv', '--rom', a.rom,
               '--warp', 'tools/debug/warp.lua', '--out', 'work/states', '--jobs', str(a.jobs)]
    if run(ss + (['--resume'] if a.resume else []), 'work/re/phase2_scenes.log'):
        fails.append('scene_states regen (work/re/phase2_scenes.log)')

    # 3. saves: the base is the autosave (slot 9) the game wrote at new game in the field_domN run (saves stay out of git)
    if run(PY + ['tools/debug/save.py', 'selftest']):
        fails.append('save.py selftest')
    rom = ndspy.rom.NintendoDSRom.fromFile(a.rom)
    shutil.rmtree('work/saves', ignore_errors=True)
    os.makedirs('work/saves')
    for g in (1, 2, 3):
        base = f'work/saves/dom{g}_base.dsv'
        shutil.copy(f'work/states/_run/field_dom{g}/{os.path.splitext(os.path.basename(a.rom))[0]}.dsv', base)
        texts = [off for off, op, _ in records(load(rom, FIRST_SCRIPT[g])) if op == 0]
        info = subprocess.run(PY + ['tools/debug/save.py', 'info', base], capture_output=True, text=True).stdout
        pc = int(re.search(rf'dom{g} slot 9 .* pc ([0-9A-F]+)', info).group(1), 16)
        later = [o for o in texts if o > pc][2]
        edits = {'names': ['--surname', '027e0469027e0469', '--given', '1880048518800485'],
                 'pc': ['--pc', f'{later:X}'], 'unlock': ['--unlock']}
        for name, args in edits.items():
            if run(PY + ['tools/debug/save.py', 'edit', base, f'work/saves/dom{g}_{name}.dsv', '--game', str(g)] + args):
                fails.append(f'save.py edit dom{g} {name}')

    # 4. edited saves load to the field
    for g in (1, 2, 3):
        if run(ss + ['--resume', '--sav-cases', f'work/saves/dom{g}_*.dsv',
                     '--sav-route', route_str(f'tools/routes/continue_dom{g}.txt'), '--sav-flag', FIELD_FLAG],
               f'work/re/phase2_sav{g}.log'):
            fails.append(f'--sav-cases dom{g} (work/re/phase2_sav{g}.log)')

    # 5. string viewer
    out = 'work/re/phase2_view'
    shutil.rmtree(out, ignore_errors=True)
    want = [off for off, op, _ in records(load(rom, 'dom2Athena_L01')) if op <= 1][:5]
    rc = run(PY + [os.path.join(SKILL, 'scripts', 'emu.py'), a.rom, '--out', out, '--script', 'tools/debug/warp.lua',
                   '--var', "SCENE='dom2Athena_L01'", '--var', 'VIEW=1', '--var', 'VIEW_TO=5', '--frames', '6000'],
             'work/re/phase2_view.log')
    log = open(os.path.join(out, 'log.txt'), encoding='utf-8').read() if os.path.exists(os.path.join(out, 'log.txt')) else ''
    got = [int(m, 16) for m in re.findall(r'^VIEW dom2Athena_L01 \d+ ([0-9A-F]+) ', log, re.M)]
    shots = [f for f in os.listdir(out) if re.match(r'v\d{4}_[0-9A-F]{5}\.png$', f)] if os.path.isdir(out) else []
    if rc or got != want or 'VIEW_DONE dom2Athena_L01 5' not in log or len(shots) != 5:
        fails.append(f'string viewer: rc {rc}, records {[hex(x) for x in got]} want {[hex(x) for x in want]}, '
                     f'{len(shots)} shots ({out})')

    print('\nPHASE 2', 'FAIL' if fails else 'PASS')
    for f in fails:
        print('  -', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
