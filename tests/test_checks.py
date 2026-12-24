"""The checks themselves notice what they are meant to notice."""
import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.compare import compare                                             # noqa: E402
from harness.jobs import Result                                                 # noqa: E402

BAD_CODE = "let count = 0;\nconst seen = new Map();\nexport function next() {\n  seen.set(count, 1);\n" \
           + "  // line\n" * 60 + "  return (count += 1);\n}\n"


def differs(old, new, program="CBTRN02C", log=False):
    results = [Result(0, text if log else b"", {} if log else {"F": text}) for text in (old, new)]
    unexplained, used = compare(program, *results)
    return bool(unexplained), used


class CompareTest(unittest.TestCase):
    def test_one_changed_byte_is_a_difference(self):
        self.assertEqual(differs(b"0000000001A", b"0000000001B"), (True, set()))

    def test_a_missing_file_and_a_longer_file_are_differences(self):
        self.assertTrue(differs(None, b"")[0])
        self.assertTrue(differs(b"a", b"ab")[0])

    def test_only_the_sign_of_a_real_zero_is_excused(self):
        self.assertEqual(differs(b"0000000000}", b"0000000000{"), (False, {"D-3"}))
        self.assertTrue(differs(b"0000000010}", b"0000000010{")[0])
        self.assertTrue(differs(b"0000000000{", b"0000000000}")[0])
        self.assertTrue(differs(b"000000000012-\n", b"000000000012+\n", log=True)[0])

    def test_an_added_sign_is_excused_only_in_the_extract_log(self):
        old, new = b"00000015014E", b"000000150145"
        self.assertEqual(differs(old, new, "CBACT01C", log=True), (False, {"D-4"}))
        self.assertTrue(differs(old, new, "CBACT01C")[0])
        self.assertTrue(differs(old, new, "CBTRN03C", log=True)[0])
        self.assertTrue(differs(old, b"000000150146", "CBACT01C", log=True)[0])


class MaintainabilityTest(unittest.TestCase):
    def test_long_functions_and_shared_state_are_found(self):
        with tempfile.TemporaryDirectory() as folder:
            pathlib.Path(folder, "bad.ts").write_text(BAD_CODE)
            printed = subprocess.run(["node", "maintainability.ts", folder], cwd=ROOT / "modern",
                                     capture_output=True, text=True, check=True).stdout
        measured = json.loads(printed)
        self.assertEqual(measured["longest"][0]["lines"], 64)
        self.assertEqual(len(measured["sharedState"]), 3)


if __name__ == "__main__":
    unittest.main()
