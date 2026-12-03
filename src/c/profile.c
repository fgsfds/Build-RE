extern int open(const char *path, int oflag, ...);
extern int write(int fd, const void *buf, unsigned int n);
extern int close(int fd);
extern void _nfree(void *ptr);

typedef struct {
    unsigned short wFlags;
    unsigned short pad;
    char szName[128];
    void *pData;
    unsigned long wSize;
} INIInstance;

int __cdecl hmiINIClose(INIInstance *inst) {
    int fd;
    if (inst->wFlags & 0x8000) {
        fd = open(inst->szName, 0x262, 0);
        if (fd == -1) {
            _nfree(inst->pData);
            return 0;
        }
        write(fd, inst->pData, inst->wSize);
        close(fd);
    }
    _nfree(inst->pData);
    return 1;
}
