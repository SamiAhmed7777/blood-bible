"""Exercise the actual bundled JSON in a temporary capability-free Blood package."""
import sys
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as d:
    shutil.copy("package.blood", d)
    source = Path("lib.blood").read_text(encoding="utf8")
    literal = json.dumps(Path("data/webu.json").read_text(encoding="utf8"), ensure_ascii=False)
    Path(d,"lib.blood").write_text(source + """
test "complete WEBU import and passage lookup" {
    let e = load_webu(""" + literal + """)?
    assert books(e).len() == 66
    assert chapters(e,19)?.len() == 150
    assert chapter(e,19,119)?.len() == 176
    assert passage(e,43,14,16,21)?.len() == 6
    assert lookup(e,44,8,37)?.text.is_empty()
    assert lookup(e,66,22,21)?.text.contains("Amen")
    let original = e.verses[1].clone()
    e.verses[1] = e.verses[0].clone()
    assert (try validate_webu(e)).is_err()
    e.verses[1] = original
    let _ = e.verses.pop()?
    assert (try validate_webu(e)).is_err()
}
""", encoding="utf8")
    subprocess.run(["blood","test","--engine",sys.argv[1] if len(sys.argv)>1 else "vm","--timeout","240","-k","complete WEBU"],
                   cwd=d,check=True)
