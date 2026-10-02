"""Build the installable addon ZIP using Python's standard library."""
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parents[1]
output = root / 'dist' / 'marionette-38.7.2-mixamo-mhx-fix2.zip'
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted((root / 'marionette').rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts or path.suffix in {'.pyc', '.pyo'}:
            continue
        relative = path.relative_to(root).as_posix()
        if relative == 'marionette/presets/preset.json':
            continue
        archive.write(path, relative)
    for name in ('README.md', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md'):
        archive.write(root / name, name)
    for path in sorted((root / 'docs').glob('*.md')):
        archive.write(path, path.relative_to(root).as_posix())
with zipfile.ZipFile(output) as archive:
    assert 'marionette/__init__.py' in archive.namelist()
    assert archive.testzip() is None
print(output)
