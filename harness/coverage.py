"""Branch coverage of the original COBOL, measured with probes placed by the reader."""
from functools import lru_cache

from reader.probes import add_probes, branch_id
from reader.program import read_program

from . import legacy

# Which source modules run for each job, and where their probe numbers start.
MODULES = {
    "CBTRN02C": {"CBTRN02C.cbl": 1}, "CBACT04C": {"CBACT04C.cbl": 1},
    "CBSTM03A": {"CBSTM03A.CBL": 1, "CBSTM03B.CBL": 501},
    "CBTRN03C": {"CBTRN03C.cbl": 1}, "CBACT01C": {"CBACT01C.cbl": 1},
}


def prepare(folder):
    """Rewrite the freshly copied sources in `folder` with probes."""
    for modules in MODULES.values():
        for source, base in modules.items():
            path = folder / source
            program = read_program(path)
            path.write_bytes(add_probes(path.read_bytes().decode("latin-1"), program, base).encode("latin-1"))


def build_probed():
    return legacy.build("probed", prepare)


@lru_cache(None)
def branches(job_name):
    """Probe number -> branch, for every branch outcome of one job, from the unprobed source."""
    found = {}
    for source, base in MODULES[job_name].items():
        program = read_program(legacy.BUILD / "clean" / source)
        for index, branch in enumerate(program.parser.branches):
            found[branch_id(base, index)] = (program.name, branch)
    return found


def hits(result):
    text = result.coverage.decode()
    return {text[i:i + 4] for i in range(0, len(text), 4)}
