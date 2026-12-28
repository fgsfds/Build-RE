/* DOS function 41h expects the filename in DS:EDX. */
extern int dos_remove_file(unsigned char service, const char *name);
#pragma aux dos_remove_file = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [edx] value [eax] modify exact [eax edx];
extern int set_dos_errno(int);
#pragma aux set_dos_errno modify exact [eax];

int remove_file_dos(const char *filename)
{
    int status = dos_remove_file(0x41, filename);
    if (status < 0)
        return set_dos_errno(status & 0xffff);
    return 0;
}
