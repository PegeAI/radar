"""Enforce the distribution boundary. Does not replace human review or a secret scanner."""
from pathlib import Path
import hashlib
import json
import re
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
FILES = set("""
LICENSE README.md README.zh.md README.ja.md README.ko.md README.es.md README.ru.md API.md NOTICE.md CONTRIBUTING.md SECURITY.md .gitignore
examples/demo.jsonl test_reader.py check_bundle.py ci/check.yml
skills/radar-reader/scripts/radar_client.py skills/radar-reader/agents/openai.yaml
skills/radar-reader/SKILL.md
""".split())

# Reviewed, static README illustrations only; no data/snapshot export.
DOC_IMAGE_SHA256 = {
    'docs/assets/radar-agent.webp': '0b1414b8db1dc62ce469de75df8197e1655b37561cb2a7169a5bc1a1b4d5ea99',
    'docs/assets/radar-cases.webp': '5cb3f8d0ad140ce70a3efabb07b083238205aa73fd53d02cce34ff4babe659ae',
    'docs/assets/radar-hero.webp': '3a1aca039cd4dae79fddcc0b4bc71fcfee513d464749683c86410a164aa51879',
}
FILES.update(DOC_IMAGE_SHA256)

# Standalone Skill ZIP: repository path -> path inside the archive below the
# top-level directory. Exactly five approved files, nothing else.
SKILL_TOP = 'radar-reader'
SKILL_PACKAGE = {
    'skills/radar-reader/SKILL.md': 'SKILL.md',
    'skills/radar-reader/scripts/radar_client.py': 'scripts/radar_client.py',
    'skills/radar-reader/agents/openai.yaml': 'agents/openai.yaml',
    'LICENSE': 'LICENSE',
    'NOTICE.md': 'NOTICE.md',
}
SKILL_ARCHIVE_PATHS = frozenset((
    'radar-reader/SKILL.md',
    'radar-reader/scripts/radar_client.py',
    'radar-reader/agents/openai.yaml',
    'radar-reader/LICENSE',
    'radar-reader/NOTICE.md',
))
SKILL_ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # fixed metadata keeps rebuild digests comparable

def inventory(root=ROOT):
    root = Path(root)
    for path in root.rglob('*'):
        name = path.relative_to(root)
        if name.parts[0] == '.git':
            continue
        if path.is_symlink() or (not path.is_dir() and name.as_posix() not in FILES):
            raise ValueError('Unexpected file or link: ' + name.as_posix())
    for name in sorted(FILES):
        path = root / name
        if not path.is_file():
            raise ValueError('Missing approved file: ' + name)
        if name in DOC_IMAGE_SHA256:
            data = path.read_bytes()
            if (not data.startswith(b'RIFF') or data[8:12] != b'WEBP' or
                    hashlib.sha256(data).hexdigest() != DOC_IMAGE_SHA256[name]):
                raise ValueError('Unreviewed documentation image: ' + name)
            continue
        text = path.read_text(encoding='utf-8')
        if re.search(r'/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}',text):
            raise ValueError('Review local path or credential in ' + name)
    license_bytes = (root / 'LICENSE').read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(license_bytes).hexdigest() != 'b6e01cf90992dc624f389730f1c391fee0d1ae0e9aec88454dc9d407be4203d9':
        raise ValueError('Review MIT text and copyright notice')
    demo = json.loads((root / 'examples/demo.jsonl').read_text(encoding='utf-8'))
    if len(demo['items']) != 2 or not all(item['key'].startswith('demo-') and item['url'].startswith('https://example.invalid/') for item in demo['items']):
        raise ValueError('Only fictional demo items are allowed')
    return sorted(FILES)

def check_skill_whitelist():
    """Validate the standalone Skill ZIP whitelist; return sorted archive paths."""
    if len(SKILL_PACKAGE) != len(SKILL_ARCHIVE_PATHS):
        raise ValueError('Standalone Skill ZIP must contain exactly five files')
    archive_paths = {SKILL_TOP + '/' + target for target in SKILL_PACKAGE.values()}
    if archive_paths != set(SKILL_ARCHIVE_PATHS):
        raise ValueError('Unexpected standalone Skill ZIP layout: ' + ', '.join(sorted(archive_paths)))
    for source in SKILL_PACKAGE:
        if source not in FILES:
            raise ValueError('Standalone Skill file outside the approved bundle: ' + source)
    return sorted(archive_paths)

def verify_skill_zip(destination, root=ROOT):
    """Fail unless the archive holds exactly the whitelisted regular files, byte-identical to their sources."""
    try:
        with zipfile.ZipFile(destination) as archive:
            if archive.testzip() is not None:
                raise ValueError('Corrupt entry in the standalone Skill ZIP')
            for info in archive.infolist():
                if info.filename.endswith('/'):
                    raise ValueError('Directory entries are not allowed: ' + info.filename)
                mode = (info.external_attr >> 16) & 0xFFFF
                if mode and stat.S_IFMT(mode) not in (stat.S_IFREG, 0):
                    raise ValueError('Symlink or non-regular entry is not allowed: ' + info.filename)
            names = archive.namelist()
            if sorted(names) != sorted(SKILL_ARCHIVE_PATHS):
                raise ValueError('Standalone Skill ZIP contents drift from the whitelist: ' + ', '.join(sorted(names)))
            source_by_target = {SKILL_TOP + '/' + target: source
                                for source, target in SKILL_PACKAGE.items()}
            for name in names:
                if archive.read(name) != (Path(root) / source_by_target[name]).read_bytes():
                    raise ValueError('Archive bytes differ from the whitelisted source: ' + name)
    except (zipfile.BadZipFile, OSError) as error:
        raise ValueError('Unreadable standalone Skill ZIP: ' + str(error)) from error

def build_skill_zip(destination, root=ROOT):
    """Build the standalone Skill ZIP and return its SHA-256 hex digest."""
    inventory(root)
    check_skill_whitelist()
    destination = Path(destination)
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as out:
        for source in sorted(SKILL_PACKAGE):
            info = zipfile.ZipInfo(SKILL_TOP + '/' + SKILL_PACKAGE[source], date_time=SKILL_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            out.writestr(info, (Path(root) / source).read_bytes())
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    verify_skill_zip(destination, root)
    return digest

def write_review_zip(destination, files, root=ROOT):
    """Existing full review bundle: every approved file under radar-reader/."""
    root = Path(root)
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as out:
        for file in files:
            out.write(root / file, 'radar-reader/' + file)

if __name__ == '__main__':
    files = inventory()
    print('Approved paths:', len(files))
    arguments = sys.argv[1:]
    if arguments[:1] == ['--zip'] and len(arguments) <= 2:
        destination = ROOT.parent / 'radar-reader-review.zip' if len(arguments) == 1 else Path(arguments[1])
        write_review_zip(destination, files)
    elif arguments[:1] == ['--skill-zip'] and len(arguments) <= 2:
        destination = ROOT.parent / 'radar-reader-skill.zip' if len(arguments) == 1 else Path(arguments[1])
        digest = build_skill_zip(destination)
        print('Standalone skill zip:', destination)
        print('SHA-256:', digest)
