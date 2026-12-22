"""Enforce the distribution boundary. Does not replace human review or a secret scanner."""
from pathlib import Path
import hashlib
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
FILES = set("""
LICENSE README.md API.md NOTICE.md CONTRIBUTING.md SECURITY.md .gitignore
examples/demo.jsonl test_reader.py check_bundle.py ci/check.yml
skills/radar-reader/scripts/radar_client.py skills/radar-reader/agents/openai.yaml
skills/radar-reader/SKILL.md
""".split())

def inventory():
    for path in ROOT.rglob('*'):
        name = path.relative_to(ROOT)
        if name.parts[0] == '.git':
            continue
        if path.is_symlink() or (not path.is_dir() and str(name) not in FILES):
            raise ValueError('Unexpected file or link: ' + str(name))
    for name in sorted(FILES):
        text = (ROOT / name).read_text(encoding='utf-8')
        if re.search(r'/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}',text):
            raise ValueError('Review local path or credential in ' + name)
    license_bytes = (ROOT / 'LICENSE').read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(license_bytes).hexdigest() != 'b6e01cf90992dc624f389730f1c391fee0d1ae0e9aec88454dc9d407be4203d9':
        raise ValueError('Review MIT text and copyright notice')
    demo = json.loads((ROOT / 'examples/demo.jsonl').read_text(encoding='utf-8'))
    if len(demo['items']) != 2 or not all(item['key'].startswith('demo-') and item['url'].startswith('https://example.invalid/') for item in demo['items']):
        raise ValueError('Only fictional demo items are allowed')
    return sorted(FILES)

if __name__ == '__main__':
    files = inventory()
    print('Approved paths:', len(files))
    if sys.argv[1:] == ['--zip']:
        with zipfile.ZipFile(ROOT.parent/'radar-reader-review.zip','w',zipfile.ZIP_DEFLATED) as out:
            for file in files:
                out.write(ROOT/file, 'radar-reader/'+file)
