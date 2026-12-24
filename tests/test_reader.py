"""The reader finds layouts and branches, and the new code agrees with the layouts it finds."""
import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness import legacy                                                      # noqa: E402
from reader.program import read_program                                         # noqa: E402

SAME_RECORD = {                     # layout in modern/src/records -> (program, COBOL record)
    "accountLayout": ("CBTRN02C.cbl", "ACCOUNT-RECORD"),
    "cardLinkLayout": ("CBTRN02C.cbl", "CARD-XREF-RECORD"),
    "transactionLayout": ("CBTRN02C.cbl", "TRAN-RECORD"),
    "categoryBalanceLayout": ("CBTRN02C.cbl", "TRAN-CAT-BAL-RECORD"),
    "interestRateLayout": ("CBACT04C.cbl", "DIS-GROUP-RECORD"),
    "transactionTypeLayout": ("CBTRN03C.cbl", "TRAN-TYPE-RECORD"),
    "transactionCategoryLayout": ("CBTRN03C.cbl", "TRAN-CAT-RECORD"),
    "customerLayout": ("CBSTM03A.CBL", "CUSTOMER-RECORD"),
}
PRINT_LAYOUTS = """
import * as records from './src/records/index.ts';
const all = Object.entries(records).filter(([name]) => name.endsWith('Layout'));
console.log(JSON.stringify(Object.fromEntries(all.map(([name, layout]) =>
  [name, Object.keys(layout.fields).map((key) => [layout.offsets[key], layout.fields[key].length])]))));
"""
SMALL = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. SMALL.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  A-RECORD.
           05  A-AMOUNT      PIC S9(7)V99 COMP-3.
           05  A-TEXT        PIC X(4).
           05  A-NUMBER REDEFINES A-TEXT PIC 9(4).
           05  A-LIST OCCURS 3 TIMES PIC S9(4) COMP.
       PROCEDURE DIVISION.
       MAIN-PARA.
           IF A-NUMBER = 1
               PERFORM OTHER-PARA
           END-IF.
           GOBACK.
       OTHER-PARA.
           EVALUATE A-TEXT
             WHEN 'A' CONTINUE
             WHEN 'B' CONTINUE
           END-EVALUATE.
"""


class ReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.sources = pathlib.Path(cls.folder.name)
        legacy.write_sources(cls.sources)
        (cls.sources / "small.cbl").write_text(SMALL)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_offsets_with_packed_redefined_and_repeated_fields(self):
        record = read_program(self.sources / "small.cbl").records[0]
        self.assertEqual([(f.name, f.offset, f.length) for f in record.children],
                         [("A-AMOUNT", 0, 5), ("A-TEXT", 5, 4), ("A-NUMBER", 5, 4), ("A-LIST", 9, 2)])
        self.assertEqual(record.length, 15)

    def test_every_outcome_is_a_branch_even_without_an_else(self):
        outcomes = [b.outcome for b in read_program(self.sources / "small.cbl").parser.branches]
        self.assertEqual(outcomes, ["true", "false", "WHEN 'A'", "WHEN 'B'", "no WHEN matched"])

    def test_control_flow(self):
        self.assertIn(("MAIN-PARA", "perform", "OTHER-PARA"), read_program(self.sources / "small.cbl").edges())

    def test_new_layouts_match_the_cobol_records(self):
        printed = subprocess.run(["node", "--input-type=module", "-e", PRINT_LAYOUTS], cwd=ROOT / "modern",
                                 capture_output=True, text=True, check=True).stdout
        layouts = json.loads(printed)
        self.assertEqual(set(layouts), set(SAME_RECORD))
        for name, (program, record_name) in SAME_RECORD.items():
            record = next(r for r in read_program(self.sources / program).records if r.name == record_name)
            fields = [[f.offset, f.length] for f in record.walk() if f.picture]
            self.assertEqual(layouts[name], fields, name)


if __name__ == "__main__":
    unittest.main()
