/* Raw DOS error, adjacent to the separately translated errno slot in BSS. */
extern unsigned long lot7p_dos_error_value;
typedef char dos_error_model[(sizeof(unsigned long) == 4 && sizeof(void *) == 4) ? 1 : -1];

unsigned long *lot7p_dos_error_address(void)
{
    return &lot7p_dos_error_value;
}
