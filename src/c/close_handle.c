/* On success clear the runtime flags. On failure the library always reports EBADF. */
void lot7p_set_handle_flags(int, unsigned long);
int *lot7p_errno_address(void);

int dos_close(unsigned short);
#pragma aux dos_close = "mov ah,3eh" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [bx] value [eax] modify exact [eax ebx]

int lot7p_close_handle(int handle)
{
    if (dos_close(handle) >= 0) {
        lot7p_set_handle_flags(handle, 0);
        return 0;
    }
    *lot7p_errno_address() = 4;
    return -1;
}
