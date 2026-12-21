"""Check workbook coverage and PNG integrity without running the exercises."""
import hashlib
from pathlib import Path
import re
import struct
import zlib

from run import ROOT, SCREENS, read


def ensure(ok, why):
    if not ok:
        raise ValueError(why)


def verify_png(path):
    data = path.read_bytes()
    ensure(data.startswith(b'\x89PNG\r\n\x1a\n') and len(data) > 2000, path)
    cursor = 8
    compressed = []
    kinds = []
    while cursor < len(data):
        size, tag = struct.unpack_from(">I4s", data, cursor)
        chunk = data[cursor+8:cursor+8+size]
        crc, = struct.unpack_from(">I", data, cursor+8+size)
        ensure(zlib.crc32(tag+chunk) == crc, path)
        kinds.append(tag)
        if tag == b'IHDR':
            width, height = struct.unpack_from('>II', chunk)
            ensure(width >= 800 and height >= 400, path)
        if tag == b'IDAT':
            compressed.append(chunk)
        cursor += size + 12
    ensure(kinds[0] == b'IHDR' and kinds[-1] == b'IEND', path)
    pixels = zlib.decompress(b''.join(compressed))
    ensure(len(pixels) >= 10000, path)
    return hashlib.sha256(data).digest()


def main():
    seen, titles, images = set(), set(), set()
    links = 0
    lessons = sorted((ROOT.parent / 'docs').glob('[0-9][0-9]-*.md'))
    lessons.append(ROOT.parent / 'lab/databases/README.md')
    ensure(len(lessons) == 31, 'Expected 31 original modules')
    index = ROOT / 'README.md'
    for i, lesson in enumerate(lessons, 1):
        module = f'{i:02}'
        page = ROOT / 'cases' / f'{module}.md'
        body = page.read_text()
        ensure(f'workplace/cases/{module}.md' in lesson.read_text(), lesson)
        ensure(f'cases/{module}.md' in index.read_text(), module)
        ensure(f"](screens/{module}-01.png)" in index.read_text(), f"Missing preview for {module}")
        entries, _ = read(module)
        checks = re.findall(r'^\*\*Check\*\* · (.+)$', body, re.M)
        ensure(len(checks) == 20, page)
        for number, title in entries[1:]:
            png = SCREENS / (number + '.png')
            ensure(body.count(f'(../screens/{png.name})') == 1, number)
            ensure(f"![{number} · " in body, f"Missing inline capture {number}")
            ensure(number not in seen and title not in titles, title)
            seen.add(number)
            titles.add(title)
            images.add(verify_png(png))
    ensure(len(seen) == len(images) == len(list(SCREENS.glob('*.png'))) == 620, 'Coverage mismatch')
    guide = ROOT / 'accounts' / 'README.md'
    account_images = set()
    for distro in ('ubuntu', 'centos', 'ubi'):
        for topic in ('account', 'permissions'):
            name = f'{distro}-{topic}.png'
            ensure(f']({name})' in guide.read_text(), name)
            account_images.add(verify_png(guide.parent / name))
    ensure(len(account_images) == 6 and images.isdisjoint(account_images), 'Account captures')
    examples = set()
    for name in ('clone', 'practice', 'manual'):
        example = ROOT / 'examples' / f'{name}.png'
        ensure(f'](examples/{name}.png)' in index.read_text(), example)
        examples.add(verify_png(example))
    ensure(len(examples) == 3 and images.isdisjoint(examples), 'Setup screenshots')
    for path in [guide, *lessons, *ROOT.glob('cases/*.md'), index, ROOT.parent/'README.md',
                 ROOT.parent/'LEARNING-PATH.md']:
        for target in re.findall(r'\]\(([^ )]+)\)', path.read_text()):
            if '://' in target or target.startswith('#'):
                continue
            ensure((path.parent / target.split('#')[0]).exists(), (path, target))
            links += 1
    print(f'PASS 31 lessons, {len(seen)} tickets, {len(images)} distinct PNGs, {len(account_images)} account captures, {len(examples)} setup captures, {links} links')


if __name__ == '__main__':
    main()
