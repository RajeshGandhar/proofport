/* Branch probe. Remembers which probes were hit in the current case and writes
 * them to the file COVERAGE. The runner asks for the write with '0000' after a
 * normal return; after an abend it happens as the process exits. */
#include <libcob.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PROBES 10000
static char hit[PROBES];
static int registered;

static void flush_hits(void) {
    FILE *f = fopen("COVERAGE", "wb");
    if (!f) return;
    for (int i = 1; i < PROBES; i++) if (hit[i]) fprintf(f, "%04d", i);
    fclose(f);
    memset(hit, 0, sizeof hit);
}

int PPCOV(const char *id) {
    int n = (id[0] - '0') * 1000 + (id[1] - '0') * 100 + (id[2] - '0') * 10 + id[3] - '0';
    if (!registered) { atexit(flush_hits); registered = 1; }
    if (n == 0) flush_hits(); else hit[n] = 1;
    return 0;
}
