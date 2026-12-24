/* Fault hook. PROOFPORT_FAULT is "NONE" or "<case> <verb> <dd> <occurrence> <status>":
 * the file statement itself runs normally, then its status is replaced. Only a statement
 * that succeeded can be turned into a failure: a real error would not also report "not found". */
#include <libcob.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int PPFAULT(const char *label, char *status) {
    static char current[128];
    static int seen;
    const char *wanted = getenv("PROOFPORT_FAULT");
    if (!wanted || strcmp(wanted, "NONE") == 0) return 0;
    if (strcmp(wanted, current) != 0) { snprintf(current, sizeof current, "%s", wanted); seen = 0; }
    char verb[16], dd[16], code[3];
    int number, occurrence;
    if (sscanf(wanted, "%d %15s %15s %d %2s", &number, verb, dd, &occurrence, code) != 5) return 0;
    char expected[40];
    snprintf(expected, sizeof expected, "%s %s", verb, dd);
    size_t n = strlen(expected);
    if (strncmp(label, expected, n) != 0 || label[n] != ' ') return 0;
    if (memcmp(status, "00", 2) == 0 && ++seen == occurrence) memcpy(status, code, 2);
    return 0;
}
