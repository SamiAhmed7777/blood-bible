#!/usr/bin/env python3
"""Reproduce the real-corpus Blood VM acceptance with temporary source fixtures."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from import_webp import import_archive, book_shards

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--blood",default="blood")
    args = p.parse_args()
    exe = shutil.which(args.blood)
    if not exe:
        raise SystemExit("Blood 0.0.27 is required")
    exe = str(Path(exe).resolve())
    edition = json.loads(import_archive(args.archive))
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="blood-webp-") as tmp:
        path = Path(tmp)
        for name in ("package.blood","lib.blood","main.blood"):
            shutil.copyfile(root/name,path/name)
        with (path/"full_corpus.blood").open("w",encoding="utf-8") as f:
            f.write("namespace blood_bible\n")
            for i,data in enumerate(book_shards(edition),1):
                # The pinned input contains no interpolation markers. Reject a
                # changed assumption instead of emitting unexpected Blood code.
                if b"$" in data:
                    raise ValueError("unexpected interpolation marker")
                literal = json.dumps(data.decode("utf-8"),ensure_ascii=False)
                count = len(json.loads(data)["verses"])
                f.write(f'test "publisher book {i:02d}" {{\n    let e = load_webp_book({literal},{i})?\n    assert e.verses.len() == {count}\n    assert chapter(e,{i},1)?.len() > 0\n}}\n')
        for command in (["check"],["lint"],["test","--engine","vm"]):
            subprocess.run([exe,*command],cwd=path,check=True)

if __name__ == "__main__":
    main()
