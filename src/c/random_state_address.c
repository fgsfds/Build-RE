/* The runtime uses this writable dword for both srand and rand. */
extern unsigned long lot7p_random_state;
typedef char random_state_model[(sizeof(unsigned long) == 4 && sizeof(void *) == 4) ? 1 : -1];

unsigned long *lot7p_random_state_address(void)
{
    return &lot7p_random_state;
}
