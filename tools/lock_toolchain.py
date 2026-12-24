"""Resolve the GnuCOBOL package closure from the MSYS2 ucrt64 database and pin it.

Run only when upgrading the compiler. Writes toolchain.lock.json, which
fetch_toolchain.py then installs with checksum checks.
"""
import json, pathlib, re, subprocess, sys, tempfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://repo.msys2.org/mingw/ucrt64/"
TAR = r"C:\Windows\System32\tar.exe"
WANT = "mingw-w64-ucrt-x86_64-gnucobol"


def read_db():
    with tempfile.TemporaryDirectory() as tmp:
        db = pathlib.Path(tmp, "ucrt64.db")
        db.write_bytes(urllib.request.urlopen(BASE + "ucrt64.db", timeout=60).read())
        subprocess.run([TAR, "-xf", str(db), "-C", tmp], check=True)
        packages, provides = {}, {}
        for desc in pathlib.Path(tmp).glob("*/desc"):
            fields = {}
            for block in desc.read_text(encoding="utf-8").strip().split("\n\n"):
                key, *values = block.splitlines()
                fields[key.strip("%")] = values
            name = fields["NAME"][0]
            packages[name] = fields
            for alias in fields.get("PROVIDES", []):
                provides.setdefault(re.split("[<>=]", alias)[0], name)
        return packages, provides


def closure(packages, provides, root):
    seen, todo = {}, [root]
    while todo:
        wanted = re.split("[<>=]", todo.pop())[0]
        name = wanted if wanted in packages else provides.get(wanted)
        if name is None:
            sys.exit(f"cannot resolve {wanted}")
        if name not in seen:
            seen[name] = packages[name]
            todo += packages[name].get("DEPENDS", [])
    return seen


if __name__ == "__main__":
    chosen = closure(*read_db(), WANT)
    lock = [{"name": n, "version": f["VERSION"][0], "file": f["FILENAME"][0],
             "sha256": f["SHA256SUM"][0], "bytes": int(f["CSIZE"][0])}
            for n, f in sorted(chosen.items())]
    (ROOT / "toolchain.lock.json").write_text(json.dumps(lock, indent=1) + "\n")
    print(len(lock), "packages", sum(p["bytes"] for p in lock) / 1e6, "MB")
    for p in lock:
        print(p["name"].replace("mingw-w64-ucrt-x86_64-", ""), p["version"], p["bytes"])
