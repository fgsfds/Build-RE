#include <string.h>

typedef struct FILE FILE;
extern int check_mscdex(void);
extern int GetCDDeviceStatus(void);
extern int DataTrackOnCD(void);
extern FILE *fopen(const char *path, const char *mode);
extern int fclose(FILE *fp);

short checkcdrom(void) {
    char buf[256];
    int drv = check_mscdex();
    if (!(GetCDDeviceStatus() & 0x800) && DataTrackOnCD()) {
        FILE *fp;
#ifdef RELEASE_SEPT
        strcpy(buf, "X:\\12345678.12");
#else
        strcpy(buf, "X:\\1234.12");
#endif
        buf[0] = (char)(drv + 'A');
        fp = fopen(buf, "rb");
        if (fp) {
            fclose(fp);
            return 1;
        }
    }
    return 0;
}

short GetCDDriveLetter(void) {
    short drv;
    if (!checkcdrom()) {
        return 0;
    }
    drv = check_mscdex();
    if (!drv) {
        return 0;
    }
    return drv + 'A';
}
