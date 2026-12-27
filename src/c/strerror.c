/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
#define LAST_ERROR 15

int sys_nerr = LAST_ERROR;
char *sys_errlist[] = {
    "Error 0", "No such file or directory", "Argument list too big",
    "Exec format error", "Bad file number", "Not enough memory",
    "Permission denied", "File exists", "Cross-device link",
    "Invalid argument", "File table overflow", "Too many open files",
    "No space left on device", "Argument too large", "Result too large",
    "Resource deadlock would occur"
};

char *strerror(int error)
{
    if (error < 0 || error > LAST_ERROR)
        return "unknown error";
    return sys_errlist[error];
}
