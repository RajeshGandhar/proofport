"""Install the pinned GnuCOBOL toolchain into .toolchain/ (nothing system-wide).

Every package named in toolchain.lock.json is downloaded in parallel ranges,
checked against its SHA-256, and unpacked with the tar that ships with Windows.
"""
import concurrent.futures as cf
import hashlib, itertools, json, pathlib, shutil, subprocess, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = ROOT / ".toolchain"
CACHE = HOME / "packages"
MIRRORS = ["https://repo.msys2.org/mingw/ucrt64/", "https://mirrors.dotsrc.org/msys2/mingw/ucrt64/"]
TAR = r"C:\Windows\System32\tar.exe"
CHUNK = 2_000_000


def fetch_range(name, start, end, first_mirror):
    for attempt in range(8):
        url = MIRRORS[(first_mirror + attempt) % len(MIRRORS)] + urllib.parse.quote(name)
        request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                data = reply.read()
            if reply.status == 206 and len(data) == end - start + 1:
                return data
        except OSError as error:
            print(f"  retry {name} {start}: {error}", flush=True)
        time.sleep(1 + attempt)
    raise RuntimeError(f"cannot download {name}")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(lock):
    turn = itertools.count()
    with cf.ThreadPoolExecutor(12) as pool:
        jobs = {}
        for package in lock:
            path = CACHE / package["file"].replace("~", "-")
            if path.exists() and sha256(path) == package["sha256"]:
                continue
            size = package["bytes"]
            jobs[path] = (package, [pool.submit(fetch_range, package["file"], at,
                                                min(at + CHUNK, size) - 1, next(turn))
                                    for at in range(0, size, CHUNK)])
        for path, (package, parts) in jobs.items():
            path.write_bytes(b"".join(part.result() for part in parts))
            if sha256(path) != package["sha256"]:
                path.unlink()
                sys.exit(f"checksum mismatch: {package['file']}")
            print("ok", package["file"], flush=True)


def main():
    if sys.platform != "win32":
        if shutil.which("cobc"):
            return
        sys.exit("On Linux use docker/Dockerfile or a system GnuCOBOL 3.2; see README.md")
    CACHE.mkdir(parents=True, exist_ok=True)
    lock = json.loads((ROOT / "toolchain.lock.json").read_text())
    download(lock)
    for package in lock:
        archive = CACHE / package["file"].replace("~", "-")
        subprocess.run([TAR, "-xf", str(archive), "-C", str(HOME)], check=True)
    print("toolchain ready:", HOME / "ucrt64")


if __name__ == "__main__":
    main()
