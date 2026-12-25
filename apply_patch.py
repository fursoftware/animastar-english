#!/usr/bin/env python3
"""Usage: apply_patch.py "Animastar (Japan) (Track 3).bin" patch/PATCH.xdelta OUTPUT_FOLDER

Makes a patched disc from your own copy of the game (Python 3, nothing else needed).
Tracks 1 and 2 must be in the same folder as track 3. The output folder gets a GDI
(disc.gdi, track01.bin, track02.raw, track03.bin) for GDEMU and for emulators."""
import mmap
import os
import sys
import zlib

ORIGINAL = {1: (705600, 0x2A231B61), 2: (2302608, 0xA9684D33), 3: (1185760800, 0x1AB00F03)}
PATCHED = {'animastar-english-v0.6.2.xdelta': 0xC8FE038F}
PREGAP = 150 * 2352     # the GDI layout leaves out the two silent seconds before track 2
GDI = '3\r\n1 0 4 2352 track01.bin 0\r\n2 450 0 2352 track02.raw 0\r\n3 45000 4 2352 track03.bin 0\r\n'


def code_table():
    """the standard VCDIFF instruction table (RFC 3284): (type, size, mode) pairs"""
    t = [((2, 0, 0), None)]
    t += [((1, s, 0), None) for s in range(18)]
    for m in range(9):
        t += [((3, s, m), None) for s in [0] + list(range(4, 19))]
    for m in range(6):
        t += [((1, a, 0), (3, c, m)) for a in range(1, 5) for c in range(4, 7)]
    for m in range(6, 9):
        t += [((1, a, 0), (3, 4, m)) for a in range(1, 5)]
    t += [((3, 4, m), (1, 1, 0)) for m in range(9)]
    return t


def number(b, p):
    v = 0
    while True:
        c = b[p]; p += 1
        v = v << 7 | c & 0x7f
        if c < 0x80:
            return v, p


def window(source, data, inst, addr, size, table):
    """decode one window; source is the part of the original it copies from"""
    out = bytearray()
    base = len(source)
    near, turn, same = [0] * 4, 0, [0] * 768
    d = i = a = 0
    while i < len(inst):
        pair = table[inst[i]]; i += 1
        for op in pair:
            if op is None:
                continue
            kind, n, mode = op
            if n == 0:
                n, i = number(inst, i)
            if kind == 1:                                   # new bytes
                out += data[d:d + n]; d += n
            elif kind == 2:                                 # one byte repeated
                out += data[d:d + 1] * n; d += 1
            else:                                           # copy
                here = base + len(out)
                if mode >= 6:
                    at = same[(mode - 6) * 256 + addr[a]]; a += 1
                else:
                    at, a = number(addr, a)
                    if mode == 1:
                        at = here - at
                    elif mode >= 2:
                        at += near[mode - 2]
                near[turn] = at; turn = (turn + 1) % 4
                same[at % 768] = at
                if at < base:
                    k = min(n, base - at)
                    out += source[at:at + k]
                    n -= k; at += k
                if n:
                    at -= base
                    if at + n <= len(out):
                        out += out[at:at + n]
                    else:
                        unit = bytes(out[at:])
                        out += (unit * (n // len(unit) + 1))[:n]
    if len(out) != size:
        raise SystemExit('Patching failed: the patch file is damaged.')
    return out


def apply(source, patch, write):
    if patch[:4] != b'\xd6\xc3\xc4\0' or patch[4] & 3:
        raise SystemExit('This is not a patch file this script can read.')
    p = 5
    if patch[4] & 4:
        n, p = number(patch, p); p += n
    table = code_table()
    while p < len(patch):
        flags = patch[p]; p += 1
        part = b''
        if flags & 2:
            raise SystemExit('This is not a patch file this script can read.')
        if flags & 1:
            n, p = number(patch, p); at, p = number(patch, p)
            part = source[at:at + n]
        _, p = number(patch, p)
        size, p = number(patch, p)
        p += 1
        nd, p = number(patch, p); ni, p = number(patch, p); na, p = number(patch, p)
        check = None
        if flags & 4:
            check = int.from_bytes(patch[p:p + 4], 'big'); p += 4
        out = window(part, patch[p:p + nd], patch[p + nd:p + nd + ni], patch[p + nd + ni:p + nd + ni + na], size, table)
        p += nd + ni + na
        if check is not None and zlib.adler32(out) != check:
            raise SystemExit('Patching failed: the result does not match.')
        write(out)


def checksum(name):
    c = 0
    with open(name, 'rb') as f:
        while block := f.read(1 << 22):
            c = zlib.crc32(block, c)
    return c


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    track3, patchfile, folder = sys.argv[1:]
    if 'Track 3' not in os.path.basename(track3):
        raise SystemExit('Choose the file that ends in "(Track 3).bin".')
    names = {n: os.path.join(os.path.dirname(track3), os.path.basename(track3).replace('Track 3', f'Track {n}')) for n in ORIGINAL}
    print('Checking your copy of the game...')
    for n, (size, crc) in ORIGINAL.items():
        if not os.path.exists(names[n]):
            raise SystemExit(f'Missing file: {names[n]}')
        if os.path.getsize(names[n]) != size or checksum(names[n]) != crc:
            raise SystemExit(f'Track {n} is not the right original (or it has already been patched).')
    if os.path.exists(os.path.join(folder, 'track03.bin')):
        raise SystemExit('The output folder already has a disc in it. Choose a new folder.')
    with open(patchfile, 'rb') as f:
        patch = f.read()
    os.makedirs(folder, exist_ok=True)
    print('Patching...')
    crc = 0
    with open(track3, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as source, \
            open(os.path.join(folder, 'track03.bin'), 'wb') as out:
        def write(block):
            nonlocal crc
            crc = zlib.crc32(block, crc); out.write(block)
        apply(source, patch, write)
    wanted = PATCHED.get(os.path.basename(patchfile))
    if wanted is not None and crc != wanted:
        raise SystemExit('Patching failed: the result does not match.')
    for n, name, skip in ((1, 'track01.bin', 0), (2, 'track02.raw', PREGAP)):
        with open(names[n], 'rb') as f, open(os.path.join(folder, name), 'wb') as out:
            f.seek(skip); out.write(f.read())
    with open(os.path.join(folder, 'disc.gdi'), 'w', newline='') as f:
        f.write(GDI)
    print('Done:', os.path.join(folder, 'disc.gdi'))


if __name__ == '__main__':
    main()
