"""Why each branch outcome of the original that the suite does not reach cannot be reached
from outside. Keyed by program, line in the compiled source and outcome."""

LOOP_GUARD = "The loop around it already ends when END-OF-FILE is 'Y', so this inner test is never false."
LAST_CODE = ("CBSTM03A asks each file only for operations that file handles, and close is the last "
             "one tested, so the test for close is never false.")
NEVER_REACHED = {
    ("CBTRN02C", 203, "false"): LOOP_GUARD,
    ("CBTRN02C", 554, "invalid key"): "The same key was read a moment earlier and nothing deletes accounts.",
    ("CBACT04C", 189, "false"): LOOP_GUARD,
    ("CBSTM03A", 271, "WHEN OTHER"): "WS-FL-DD only ever holds the four names that have a branch.",
    ("CBSTM03A", 291, "false"): LOOP_GUARD,
    ("CBSTM03B", 118, "WHEN OTHER"): "CBSTM03A only passes the four names that have a branch.",
    ("CBSTM03B", 146, "false"): LAST_CODE,
    ("CBSTM03B", 170, "false"): LAST_CODE,
    ("CBSTM03B", 195, "false"): LAST_CODE,
    ("CBSTM03B", 220, "false"): LAST_CODE,
    ("CBTRN03C", 171, "false"): LOOP_GUARD,
    ("CBACT01C", 148, "false"): LOOP_GUARD,
}
