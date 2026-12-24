/* Berkeley DB forces its files to disk on every create and close. That protects
 * against power loss and does not change what is in the file, so the scratch
 * files here skip it. Berkeley DB offers a hook for this; its Windows build
 * ignores the hook, so there the one import FlushFileBuffers is redirected
 * inside this process. */
#include <db.h>

static int skip_fsync(int fd) { (void)fd; return 0; }

#ifdef _WIN32
#include <windows.h>

static BOOL WINAPI skip_flush(HANDLE file) { (void)file; return TRUE; }

static void redirect_flush(void) {
    char *base = (char *)GetModuleHandleA("libdb-6.2.dll");
    if (!base) return;
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    DWORD at = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress;
    FARPROC target = GetProcAddress(GetModuleHandleA("kernel32.dll"), "FlushFileBuffers");
    for (IMAGE_IMPORT_DESCRIPTOR *d = (void *)(base + at); d->Name; d++) {
        for (IMAGE_THUNK_DATA *t = (void *)(base + d->FirstThunk); t->u1.Function; t++) {
            if ((FARPROC)t->u1.Function != target) continue;
            DWORD old;
            VirtualProtect(&t->u1.Function, sizeof t->u1.Function, PAGE_READWRITE, &old);
            t->u1.Function = (ULONG_PTR)skip_flush;
            VirtualProtect(&t->u1.Function, sizeof t->u1.Function, old, &old);
        }
    }
}
#else
static void redirect_flush(void) {}
#endif

static void disable_disk_flush(void) {
    db_env_set_func_fsync(skip_fsync);
    redirect_flush();
}
