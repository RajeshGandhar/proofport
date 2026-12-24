/* The few file calls that are spelled differently on Windows and POSIX. */
#include <fcntl.h>
#ifdef _WIN32
#include <direct.h>
#include <io.h>
#define make_dir(p) _mkdir(p)
#define remove_dir(p) _rmdir(p)
#define truncate_file(fd) _chsize(fd, 0)
#else
#include <sys/stat.h>
#include <unistd.h>
#define make_dir(p) mkdir(p, 0700)
#define remove_dir(p) rmdir(p)
#define truncate_file(fd) ftruncate(fd, 0)
#define _lseek lseek
#define _O_RDWR O_RDWR
#define _putenv_s(name, value) setenv(name, value, 1)
#define _access access
#define _open open
#define _dup dup
#define _dup2 dup2
#define _close close
#define _setmode(fd, mode) ((void)0)
#define _O_CREAT O_CREAT
#define _O_TRUNC O_TRUNC
#define _O_WRONLY O_WRONLY
#define _O_BINARY 0
#endif
