/* Adapted from Deer-RE 66896e14 for the DOS CLIB3R member. */
typedef void (__interrupt __far *InterruptHandler)(void);
extern unsigned char _Extender;

/* Leave the vector in EBX while testing AH. The extended DOS service
   needs the full service number in EAX before loading the vector into CL. */
extern unsigned service_number(unsigned);
#pragma aux service_number = parm nomemory [eax] value [eax] modify exact [];
extern unsigned char extender_type(unsigned char);
#pragma aux extender_type = parm nomemory [ah] value [ah] modify exact [ecx edx];

/* Both DOS services return ES:EBX. Binding that far address to DX:EBX
 * captures ES before the pop. Watcom then returns the offset in EAX.
 * The interrupt pair handles ES locally, including on the extender path. */
extern InterruptHandler read_vector(unsigned, unsigned char);
#pragma aux read_vector = "push es" "int 21h" \
    parm [eax] [cl] value [es ebx] modify exact [eax ebx ecx edx es];

extern InterruptHandler restore_vector_es(InterruptHandler);
#pragma aux restore_vector_es = "pop es" parm [dx ebx] value [dx ebx] modify exact [es];

InterruptHandler _dos_getvect(unsigned vector);
#pragma aux _dos_getvect modify exact [eax edx es];

InterruptHandler _dos_getvect(unsigned vector)
{
    unsigned char extender = extender_type(_Extender);

    if (extender >= 2 && extender <= 8)
        return restore_vector_es(read_vector(service_number(0x2502), vector));
    return restore_vector_es(read_vector((vector & 255) | 0x3500, 0));
}
