"""Builds the original COBOL programs with the pinned GnuCOBOL and runs them on cases."""
import hashlib, os, pathlib, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

from .jobs import JOBS, MISSING, UNOPENABLE, Result

ROOT = pathlib.Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "carddemo"
BUILD = ROOT / "build" / "legacy"
TOOLCHAIN = ROOT / ".toolchain" / "ucrt64"
DLL, EXE = (".dll", ".exe") if os.name == "nt" else (".so", "")
COBOL_FLAGS = ["-std=ibm", "-fsign=EBCDIC"]
CRASHED = -1            # return code reported when the process died without an abend code
ABEND_CODES = (998, 999)
# Windows hands back the whole abend code as the exit status; POSIX keeps only its low eight bits.
EXIT_STATUS = {code if os.name == "nt" else code & 0xFF: code for code in ABEND_CODES}


def fingerprint():
    """Hash of everything the compiled programs depend on."""
    digest = hashlib.sha256()
    for folder in ("vendor/carddemo", "legacy", "reader", "harness", "toolchain.lock.json"):
        path = ROOT / folder
        for file in [path] if path.is_file() else sorted(path.rglob("*")):
            if file.is_file() and file.suffix in (".cbl", ".CBL", ".cpy", ".CPY", ".c", ".h", ".tmpl", ".json") \
                    or file.name in ("legacy.py", "jobs.py", "coverage.py", "probes.py", "flow.py", "source.py"):
                digest.update(file.read_bytes())
    return digest.hexdigest()


def clock_text(year, month, day, hour=0, minute=0, second=0, hundredths=0):
    """GnuCOBOL freezes its clock below the second only when given nine decimals."""
    return f"{year:04d}/{month:02d}/{day:02d} {hour:02d}:{minute:02d}:{second:02d}.{hundredths:02d}0000000"


def environment(clock="2024/01/31 23:59:58.000000000"):
    env = dict(os.environ)
    if TOOLCHAIN.exists():
        env["PATH"] = f"{TOOLCHAIN / 'bin'}{os.pathsep}{env['PATH']}"
        env["COB_CONFIG_DIR"] = str(TOOLCHAIN / "share/gnucobol/config")
        env["COB_COPY_DIR"] = str(TOOLCHAIN / "share/gnucobol/copy")
    env["COB_CURRENT_DATE"] = clock
    return env


def _run(command, cwd):
    env = environment()
    exe = shutil.which(command[0], path=env["PATH"])
    if exe is None:
        sys.exit(f"{command[0]} not found. Run: py tools/fetch_toolchain.py")
    done = subprocess.run([exe, *map(str, command[1:])], cwd=cwd, env=env,
                          capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{' '.join(map(str, command))}\n{done.stdout}{done.stderr}")
    return done.stdout


def compiler_version():
    return _run(["cobc", "--version"], ROOT).splitlines()[0].strip()


def patched_source(name):
    """Return (text, reason) for a vendored file; the reason is empty if unchanged."""
    folder = "cbl" if name.lower().endswith(".cbl") else "cpy"
    text = (VENDOR / folder / name).read_bytes().decode("latin-1").replace("\r\n", "\n")
    if name == "CUSTREC.cpy":
        fixed = re.sub(r"^\t+ *05", " " * 11 + "05", text, flags=re.M).expandtabs(1)
        return fixed, "tab-indented lines run past column 72; tabs replaced by spaces"
    if name == "CBSTM03A.CBL":
        start = text.index("           SET ADDRESS OF PSA-BLOCK   TO PSAPTR.")
        end = text.index("           OPEN OUTPUT STMT-FILE HTML-FILE.")
        return text[:start] + text[end:], (
            "removed the walk through z/OS control blocks (PSA, TCB, TIOT) that only lists DD names")
    return text, ""


def write_sources(folder):
    folder.mkdir(parents=True, exist_ok=True)
    reasons = {}
    for path in [*sorted((VENDOR / "cbl").iterdir()), *sorted((VENDOR / "cpy").iterdir())]:
        text, reason = patched_source(path.name)
        (folder / path.name).write_bytes(text.encode("latin-1"))
        if reason:
            reasons[path.name] = reason
    return reasons


def _key_module(file):
    offset, length = file.key
    fields, at = [], 0
    for name, (start, size) in sorted({"KF-KEY": file.key, "KF-ALT": file.alternate or None}.items(),
                                      key=lambda kv: kv[1] or (9999, 0)) if file.alternate else [("KF-KEY", file.key)]:
        if start > at:
            fields.append(f"           05  FILLER PIC X({start - at}).")
        fields.append(f"           05  {name} PIC X({size}).")
        at = start + size
    fields.append(f"           05  FILLER PIC X({file.record_length - at}).")
    alternate = "                  ALTERNATE RECORD KEY IS KF-ALT WITH DUPLICATES" if file.alternate else "      *"
    text = (ROOT / "legacy/runner/keyed.cbl.tmpl").read_text()
    return (text.replace("@NAME@", file.key_module).replace("@ALTERNATE@", alternate)
            .replace("@FIELDS@", "\n".join(fields)).replace("@LENGTH@", str(file.record_length)))


def _spec(job, probed):
    lines = [f"{job.program} {int(job.takes_parm)} {int(probed)}"]
    lines += [f"{f.dd} {f.direction} {'idx' if f.indexed else 'seq'} {f.record_length} {f.key_module}"
              for f in job.files]
    return "\n".join(lines) + "\n"


def build(variant="clean", prepare=None):
    """Compile every module into build/legacy/<variant>. `prepare` may rewrite the sources first."""
    out = BUILD / variant
    stamp, wanted = out / "BUILT", fingerprint()
    if stamp.exists() and stamp.read_text() == wanted:
        return
    shutil.rmtree(out, ignore_errors=True)
    write_sources(out)
    if prepare:
        prepare(out)
    modules = [job.source for job in JOBS.values()] + ["CBSTM03B.CBL"]
    commands = [["cobc", "-m", *COBOL_FLAGS, "-I", ".", source, "-o", pathlib.Path(source).stem + DLL]
                for source in modules]
    for file in {f.key_module: f for job in JOBS.values() for f in job.files if f.indexed}.values():
        (out / f"{file.key_module}.cob").write_text(_key_module(file))
        commands.append(["cobc", "-m", "-std=ibm", f"{file.key_module}.cob", "-o", file.key_module + DLL])
    for stub in (ROOT / "legacy" / "stubs").iterdir():
        commands.append(["cobc", "-m", "-std=ibm", stub, "-o", stub.stem + DLL])
    commands.append(["gcc", "-O2", ROOT / "legacy/runner/runner.c", "-o", "runner" + EXE, "-lcob", "-ldb"])
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda command: _run(command, out), commands))
    for job in JOBS.values():
        (out / f"{job.program}.spec").write_text(_spec(job, probed=prepare is not None))
    stamp.write_text(wanted)


def _pack(job, cases):
    parts = [struct.pack("<I", len(cases))]
    for case in cases:
        fault = case.fault.encode()
        parts += [struct.pack("<I", len(case.parm)), case.parm, struct.pack("<I", len(fault)), fault]
        for file in job.files:
            data = case.files.get(file.dd, MISSING)
            state = 0 if data is MISSING else 2 if data == UNOPENABLE else 1
            body = data if state == 1 else b""
            parts += [struct.pack("<II", state, len(body)), body]
    return b"".join(parts)


def _unpack(job, blob):
    count, at = struct.unpack_from("<I", blob)[0], 4
    results = []

    def block():
        nonlocal at
        exists, length = blob[at], struct.unpack_from("<I", blob, at + 1)[0]
        body = blob[at + 5: at + 5 + length]
        at += 5 + length
        return body if exists else None

    for _ in range(count):
        code = struct.unpack_from("<i", blob, at)[0]
        at += 4
        sysout = block()
        files = {f.dd: block() for f in job.outputs}
        results.append(Result(code, sysout or b"", files, block() or b""))
    return results


def run(job, cases, clock, variant="clean"):
    """Run all cases of one job in one scratch folder and return their results in order."""
    home = BUILD / variant
    env = environment(clock)
    env["COB_LIBRARY_PATH"] = str(home)
    env["COB_PHYSICAL_CANCEL"] = "true"      # reload the program, or file record areas leak between cases
    with tempfile.TemporaryDirectory(prefix="proofport-", ignore_cleanup_errors=True) as scratch:
        cases_path, results_path = pathlib.Path(scratch, "cases"), pathlib.Path(scratch, "results")
        cases_path.write_bytes(_pack(job, cases))
        command = [str(home / ("runner" + EXE)), str(home / f"{job.program}.spec"),
                   str(cases_path), str(results_path)]
        extra = []
        for _ in range(len(cases) + 1):
            done = subprocess.run(command + extra, cwd=scratch, env=env, capture_output=True)
            if done.returncode == 0:
                return _unpack(job, results_path.read_bytes())
            if done.returncode == 77:
                raise RuntimeError(done.stderr.decode(errors="replace"))
            code = EXIT_STATUS.get(done.returncode, CRASHED)
            extra = ["resume", str(code)]
        raise RuntimeError("runner made no progress")
