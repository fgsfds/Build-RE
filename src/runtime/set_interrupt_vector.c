/* Adapted from Deer-RE 66896e14 for the DOS CLIB3R member. */
extern unsigned char _Extender;

/* The extender takes the vector in CL. DOS takes it in AL.
 * Both services expect the handler at DS:EDX. */
extern void load_selector(unsigned selector);
#pragma aux load_selector = "push ds" "mov ds,cx" parm [ecx] modify exact [];
extern unsigned char load_dos_selector(unsigned selector, unsigned vector);
#pragma aux load_dos_selector = "push ds" "mov ds,cx" parm [ecx] [eax] value [al] modify exact [];

extern void write_extender_vector(unsigned char service, unsigned char operation,
                                  unsigned char vector, unsigned offset);
#pragma aux write_extender_vector = "int 21h" parm [ah] [al] [cl] [edx] modify exact [eax ebx ecx edx];
extern void restore_selector(void);
#pragma aux restore_selector = "pop ds" modify exact [];

extern void write_dos_vector(unsigned char service, unsigned char vector, unsigned offset);
#pragma aux write_dos_vector = "int 21h" "pop ds" parm [ah] [al] [edx] modify exact [eax ebx ecx edx];

void _dos_setvect(unsigned, void (*)(void), unsigned);
#pragma aux _dos_setvect parm [eax] [ebx] [ecx] modify exact [eax ebx ecx];
void _dos_setvect(unsigned vector, void (*handler)(void), unsigned selector)
{
    unsigned char extender = _Extender;

    /* Keep both exits. After changing DS, only registers are used
     * until the previous selector has been restored. */
    if (extender >= 2 && extender <= 8) {
        load_selector(selector);
        write_extender_vector(0x25, 4, (unsigned char)vector, (unsigned)handler);
        restore_selector();
    } else {
        write_dos_vector(0x25, load_dos_selector(selector, vector), (unsigned)handler);
    }
}
