/* Adapted from Fate-RE and Deer-RE's DOS vector lookup. Extenders 2 through 8
   take the vector in CL. DOS takes it in AL. 8C C2 reads ES into EDX. */
unsigned long low_vector(unsigned long);
#pragma aux low_vector = parm [ebx] value [ebx] modify exact []

typedef void __far *lot7p_far_pointer;
extern unsigned char lot7p_dos_extender_kind;

lot7p_far_pointer read_vector(unsigned short, unsigned char);
#pragma aux read_vector = "push es" "int 21h" 0x8c 0xc2 "pop es" \
    parm [ax] [cl] value [dx ebx] modify exact [eax ebx ecx edx]

lot7p_far_pointer lot7p_get_interrupt_vector(unsigned long);
#pragma aux lot7p_get_interrupt_vector parm [eax] modify exact [eax edx]
lot7p_far_pointer lot7p_get_interrupt_vector(unsigned long vector)
{
    if (lot7p_dos_extender_kind >= 2 && lot7p_dos_extender_kind <= 8)
        return read_vector(0x2502, (unsigned char)low_vector(vector));
    return read_vector(low_vector(vector & 255) | 0x3500, 0);
}
