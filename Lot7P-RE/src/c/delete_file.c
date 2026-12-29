/* DOS 41h leaves an error in AX on carry. The rotate pair copies CF to bit 31. */
int lot7p_set_dos_error(unsigned long);
int dos_delete(const char *);
#pragma aux dos_delete = "mov ah,41h" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [edx] value [eax] modify exact [eax]

int lot7p_delete_file(const char *path)
{
    int status = dos_delete(path);
    if (status < 0) return lot7p_set_dos_error((unsigned short)status);
    return 0;
}
