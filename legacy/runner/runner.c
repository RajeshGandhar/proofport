/* Runs one original COBOL program over many cases, one fresh set of files per case.
 *
 * usage: runner JOB.spec CASES.bin RESULTS.bin [resume EXITCODE]
 *
 * The spec is written by harness/legacy.py: program name, whether it takes a
 * parameter, whether it carries probes; then one line per file: DD direction organisation record-length key-module. Between cases the program is
 * cancelled, so WORKING-STORAGE starts from its VALUE clauses again. If the
 * program ends the process (abend, runtime error, crash), harness/legacy.py starts the
 * runner again with "resume", which collects the files that case left behind.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "noflush.h"
#include "platform.h"
#include <libcob.h>

#define MAX_FILES 12
#define MAX_RECORD 1000

typedef struct {
    char dd[16], direction[4], organisation[4], key_module[16];
    int record_length;
    char *empty[2];           /* bytes of a new, empty indexed file and its alternate index */
    long empty_size[2];
    int was_directory;
} FileSpec;

static FileSpec files[MAX_FILES];
static int file_count;
static char program[16];
static int takes_parm, probed;

static void die(const char *what, const char *detail) {
    fprintf(stderr, "runner: %s %s\n", what, detail);
    exit(77);
}

static void read_spec(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) die("cannot open", path);
    if (fscanf(f, "%15s %d %d", program, &takes_parm, &probed) != 3) die("bad spec", path);
    while (file_count < MAX_FILES) {
        FileSpec *s = &files[file_count];
        if (fscanf(f, "%15s %3s %3s %d %15s", s->dd, s->direction, s->organisation,
                   &s->record_length, s->key_module) != 5) break;
        file_count++;
    }
    fclose(f);
}

static uint32_t read_u32(FILE *f) {
    uint32_t v;
    if (fread(&v, 4, 1, f) != 1) die("short read in", "cases");
    return v;
}

static void write_u32(FILE *f, uint32_t v) { fwrite(&v, 4, 1, f); }

/* Every file operation is slow on a machine with a virus scanner, so only undo
 * what the previous case can have left: inputs that will be written again are
 * simply overwritten. */
static void clear_dataset(FileSpec *s, int next_state) {
    if (s->was_directory) remove_dir(s->dd);
    if (next_state != 1 || s->was_directory) remove(s->dd);
    s->was_directory = next_state == 2;
}

/* op: O open output, U open for update, W write, I open input, R read next, C close */
static int indexed(const FileSpec *s, char op, char *record) {
    char name[16], status[3] = "00";
    memset(name, ' ', sizeof name);
    memcpy(name, s->dd, strlen(s->dd));
    void *args[4] = {&op, name, status, record};
    cob_call(s->key_module, 4, args);
    return (status[0] - '0') * 10 + status[1] - '0';
}

static char *read_all(const char *path, long *size) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    *size = ftell(f);
    rewind(f);
    char *data = malloc(*size + 1);
    *size = (long)fread(data, 1, *size, f);
    fclose(f);
    return data;
}

static void write_all(const char *path, const char *data, long size) {
    FILE *f = fopen(path, "wb");
    if (!f) die("cannot create", path);
    fwrite(data, 1, size, f);
    fclose(f);
}

/* Creating an indexed file is slow, so each shape is created once and copied. */
static void create_empty_indexed(FileSpec *s) {
    char record[MAX_RECORD], alternate[24];
    snprintf(alternate, sizeof alternate, "%s.1", s->dd);
    if (!s->empty[0]) {
        indexed(s, 'O', record);
        indexed(s, 'C', record);
        s->empty[0] = read_all(s->dd, &s->empty_size[0]);
        s->empty[1] = read_all(alternate, &s->empty_size[1]);
        return;
    }
    write_all(s->dd, s->empty[0], s->empty_size[0]);
    if (s->empty[1]) write_all(alternate, s->empty[1], s->empty_size[1]);
}

static void load_indexed(FileSpec *s, const char *data, uint32_t length) {
    char record[MAX_RECORD];
    create_empty_indexed(s);
    if (length == 0) return;
    if (indexed(s, 'U', record) != 0) die("cannot load", s->dd);
    for (uint32_t at = 0; at + s->record_length <= length; at += s->record_length) {
        memcpy(record, data + at, s->record_length);
        int status = indexed(s, 'W', record);
        if (status != 0 && status != 2) die("load failed for", s->dd);
    }
    indexed(s, 'C', record);
}

/* A dataset that cannot be opened. On Windows a directory in its place refuses every open. POSIX opens a
 * directory for reading and fails only at the first read, so there a sequential input gets a file without
 * any permission instead. Root can open that too, and the case would then test something else. */
static void block_dataset(FileSpec *s) {
#ifndef _WIN32
    if (strcmp(s->organisation, "seq") == 0 && strcmp(s->direction, "in") == 0) {
        int fd = open(s->dd, O_CREAT | O_TRUNC | O_WRONLY, 0);
        if (fd < 0) die("cannot create", s->dd);
        close(fd);
        fd = open(s->dd, O_RDONLY);
        if (fd < 0) return;
        close(fd);
        die("an unreadable file can still be read. Run the checks as an ordinary user, not as root:", s->dd);
    }
#endif
    make_dir(s->dd);
}

static void create_input(FileSpec *s, int state, const char *data, uint32_t length) {
    if (state == 2) { block_dataset(s); return; }
    if (state == 0) return;
    if (strcmp(s->organisation, "idx") == 0) { load_indexed(s, data, length); return; }
    write_all(s->dd, data, length);
}

static void append_file(FILE *out, const char *path) {
    long size = 0;
    char *data = read_all(path, &size);
    fputc(data != NULL, out);
    write_u32(out, (uint32_t)size);
    if (data) fwrite(data, 1, size, out);
    free(data);
}

static void append_indexed(FILE *out, const FileSpec *s) {
    char record[MAX_RECORD];
    if (_access(s->dd, 0) != 0 || indexed(s, 'I', record) != 0) {
        fputc(0, out); write_u32(out, 0); return;
    }
    fputc(1, out);
    long length_at = ftell(out);
    write_u32(out, 0);
    uint32_t total = 0;
    while (indexed(s, 'R', record) == 0) {
        fwrite(record, 1, s->record_length, out);
        total += s->record_length;
    }
    indexed(s, 'C', record);
    fseek(out, length_at, SEEK_SET);
    write_u32(out, total);
    fseek(out, 0, SEEK_END);
}

static int saved_stdout;

static int sysout = -1;

static void capture_begin(void) {
    fflush(stdout);
    if (sysout < 0) sysout = _open("SYSOUT", _O_CREAT | _O_TRUNC | _O_RDWR | _O_BINARY, 0600);
    truncate_file(sysout);
    _lseek(sysout, 0, SEEK_SET);
    _dup2(sysout, 1);
    _setmode(1, _O_BINARY);
}

static void capture_end(void) {
    fflush(stdout);
    _dup2(saved_stdout, 1);
}

static void collect(FILE *out, int return_code) {
    write_u32(out, (uint32_t)return_code);
    append_file(out, "SYSOUT");
    for (int i = 0; i < file_count; i++) {
        if (strcmp(files[i].direction, "in") == 0) continue;
        if (strcmp(files[i].organisation, "idx") == 0) append_indexed(out, &files[i]);
        else append_file(out, files[i].dd);
    }
    append_file(out, probed ? "COVERAGE" : "NONE");
}

static int run_program(const char *parm, uint32_t parm_length) {
    unsigned char block[130];
    void *args[1] = {block};
    memset(block, 0, sizeof block);
    block[0] = (unsigned char)(parm_length >> 8);
    block[1] = (unsigned char)parm_length;
    memcpy(block + 2, parm, parm_length);
    return cob_call(program, takes_parm, args);
}

static void run_case(FILE *cases, FILE *out, uint32_t number) {
    static char parm[128], fault[128], numbered[160];
    uint32_t parm_length = read_u32(cases);
    if (fread(parm, 1, parm_length, cases) != parm_length) die("short", "parm");
    uint32_t fault_length = read_u32(cases);
    if (fread(fault, 1, fault_length, cases) != fault_length) die("short", "fault");
    fault[fault_length] = 0;
    snprintf(numbered, sizeof numbered, "%u %s", number, fault);
    _putenv_s("PROOFPORT_FAULT", fault_length ? numbered : "NONE");
    for (int i = 0; i < file_count; i++) {
        uint32_t state = read_u32(cases), length = read_u32(cases);
        char *data = malloc(length + 1);
        if (fread(data, 1, length, cases) != length) die("short", files[i].dd);
        clear_dataset(&files[i], (int)state);
        create_input(&files[i], (int)state, data, length);
        free(data);
    }
    capture_begin();
    int return_code = run_program(parm, parm_length);
    cob_cancel(program);
    cob_cancel("CBSTM03B");
    if (probed) {
        char flush[] = "0000";
        void *args[1] = {flush};
        cob_call("PPCOV", 1, args);
    }
    capture_end();
    collect(out, return_code);
}

static void skip_case(FILE *cases) {
    fseek(cases, read_u32(cases), SEEK_CUR);
    fseek(cases, read_u32(cases), SEEK_CUR);
    for (int i = 0; i < file_count; i++) {
        read_u32(cases);
        fseek(cases, read_u32(cases), SEEK_CUR);
    }
}

int main(int argc, char **argv) {
    disable_disk_flush();
    if (argc < 4) die("usage:", "runner SPEC CASES RESULTS [resume CODE]");
    read_spec(argv[1]);
    FILE *cases = fopen(argv[2], "rb");
    if (!cases) die("cannot open", argv[2]);
    uint32_t total = read_u32(cases), done = 0;
    FILE *out = fopen(argv[3], argc > 5 ? "r+b" : "w+b");
    if (!out) die("cannot open", argv[3]);
    saved_stdout = _dup(1);
    cob_init(0, NULL);
    if (argc > 5) {
        done = read_u32(out);
        fseek(out, 0, SEEK_END);
        for (uint32_t i = 0; i < done; i++) skip_case(cases);
        skip_case(cases);
        collect(out, atoi(argv[5]));
        done++;
        for (int i = 0; i < file_count; i++) files[i].was_directory = 1;   /* unknown */
    }
    for (; ; done++) {
        fseek(out, 0, SEEK_SET);
        write_u32(out, done);
        fseek(out, 0, SEEK_END);
        fflush(out);
        if (done == total) break;
        run_case(cases, out, done);
    }
    fclose(out);
    return 0;
}
