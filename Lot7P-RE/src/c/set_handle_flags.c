/* Bit 14 marks a descriptor whose terminal state has been determined. */
extern unsigned long *lot7p_handle_flags;
void lot7p_set_handle_flags(int, unsigned long);
#pragma aux lot7p_set_handle_flags parm [eax] [edx] modify exact [eax edx]
void lot7p_set_handle_flags(int handle, unsigned long flags)
{
    lot7p_handle_flags[handle] = flags | 0x4000UL;
}
