/* Watcom DOS vector service adapted from Fate-RE through Deer-RE. */
typedef void (__interrupt __far *InterruptHandler)(void);
extern unsigned char _Extender;

/* ES:EBX is the far address. The selector move is MOV EDX,ES (8C C2).
 * The Watcom assembler adds a 66h prefix for MOV DX,ES. */
extern InterruptHandler read_vector(unsigned, unsigned char);
#pragma aux read_vector = "push es" "int 21h" "db 0x8c,0xc2" "pop es" "mov eax,ebx" \
    parm [eax] [cl] value [dx eax] modify exact [eax ebx ecx edx];

InterruptHandler _dos_getvect(unsigned vector)
{
    int extender = _Extender;

    if (extender >= 2 && extender <= 8)
        return read_vector(0x2502, vector);
    return read_vector((vector & 255) | 0x3500, 0);
}
