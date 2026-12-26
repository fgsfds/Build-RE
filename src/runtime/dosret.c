/* DOS status handling adapted from Fate-RE. See README.md. */
extern unsigned char _osmajor;
extern void __set_doserrno(unsigned);
#pragma aux __set_doserrno modify exact [eax];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];

/* Signed errno values for the normalized DOS error number. */
static signed char xlat[20] = {
    0, 9, 1, 1, 11, 6, 4, 5, 5, 5,
    2, 3, -1, -1, 7, 8, 6, 8, 1, -1
};

int __set_errno_dos(unsigned status);
int _dosretax(unsigned status, int failed);

int _dosret0(unsigned status, int failed)
{
    if (failed)
        return _dosretax(status, failed);
    return 0;
}

int _dosretax(unsigned status, int failed)
{
    if (failed)
        return __set_errno_dos(status);
    return status;
}

int __set_errno_dos(unsigned status)
{
    unsigned char code = status;

    __set_doserrno((unsigned char)status);
    if (status < 256) {
        /* End the full status lifetime before Watcom reuses EBX for the code. */
        status = 0;
        if ((int)_osmajor >= 3) {
            int raw = code;
            if (raw == 0x50)
                code = 0x0e;
            else if (raw >= 0x22)
                code = 0x13;
            else if (raw >= 0x20)
                code = 5;
        }
        if ((int)code > 0x13)
            code = 0x13;
        __set_errno(xlat[code]);
    } else {
        /* An explicit errno in the high byte overrides the mapping. */
        __set_errno((status >> 8) & 255);
    }
    return -1;
}
