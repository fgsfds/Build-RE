/* Install and remove the DOS/4G or Windows software x87 handler. */
typedef unsigned char Byte;

/* Only the two bytes changed by these entry points are named. */
typedef struct {
    Byte reserved[62], has_87, reserved_3f, msw_bits;
} ExtenderInfo;

#define EMULATE_87 4

extern void __int7(void);
#pragma aux __int7 "*";
extern void _dos_setvect(unsigned, void __far *);
#pragma aux _dos_setvect parm reverse [cx ebx] [eax];

static Byte hooked = 0, has_wgod_emu = 0;
static Byte FPArea[128];

extern Byte windows_mode(unsigned);
#pragma aux windows_mode = "int 2fh" parm [eax] value [al];

/* Windows 386 debugger services use AH=FAh and a function number in AL. */
extern Byte windows_arguments(unsigned b, unsigned c, unsigned d, Byte function);
#pragma aux windows_arguments = "" parm [ebx] [ecx] [edx] [al] value [al] modify exact [ah];
extern unsigned short windows_service(Byte service, Byte function);
#pragma aux windows_service = "int 2fh" parm [ah] [al] value [ax] modify exact [eax ebx ecx edx];
#define WINDOWS_87(fn, b, c, d) windows_service(0xfa, windows_arguments(b, c, d, fn))

/* MOV EAX,CS. WCC386 rejects the 32-bit destination in its inline
   assembler and emits an operand-size prefix for MOV AX,CS. */
extern unsigned code_segment(void);
#pragma aux code_segment = 0x8c 0xc8 value [eax];

/* The full state offset goes in EBX, with a second copy of its high
   word in CX. This constraint lets the compiler share one address load. */
extern unsigned area_offset(unsigned);
#pragma aux area_offset = parm [ebx] value [ebx] modify exact [];
extern int query_vendor(unsigned, const char *);
#pragma aux query_vendor = "push es" "int 31h" "sbb eax,eax" "pop es" parm [eax] [esi] value [eax] modify [edi];

/* Installation keeps the Windows flag in DH and the DOS flag in DL.
 * The DOS flag survives both the CR0 update and the version query. */
extern Byte emulator_flag(Byte);
#pragma aux emulator_flag = "" parm [dh] value [dh] modify exact [];
extern unsigned control_register(void);
#pragma aux control_register = "mov eax,cr0" value [eax];
extern void set_control_register(unsigned);
#pragma aux set_control_register = "mov cr0,eax" parm [eax];
extern void dos_version(Byte);
#pragma aux dos_version = "int 21h" parm [ah] modify [eax];
extern Byte enable_emulation(unsigned control, Byte active);
#pragma aux enable_emulation = "mov cr0,eax" parm [eax] [dl] value [dl];
extern unsigned control_in_eax(unsigned);
#pragma aux control_in_eax = "" parm [eax] value [eax] modify exact [];

Byte __hook387(ExtenderInfo __far *);
#pragma aux __hook387 "*";
Byte __hook387(ExtenderInfo __far *info)
{
    union { unsigned value; unsigned short ax; } request;
    Byte mode, active;

    /* At entry EAX holds the offset of the far info pointer. */
    request.value = (unsigned)info;
    request.ax = 0x1600;
    mode = windows_mode(request.value);

    if (mode && mode != 0x80 && WINDOWS_87(0, 0, 0, 0) == 0x666 &&
        !WINDOWS_87(0x22, 0, 0, 0)) {
        unsigned selector, state;

        has_wgod_emu = emulator_flag(1);
        WINDOWS_87(0x1e, 0, 0, 0);
        selector = code_segment();
        state = area_offset((unsigned)FPArea);
        WINDOWS_87(0x20, state, state >> 16, selector);
        return 1;
    }
    if (info && !query_vendor(0xa00, "RATIONAL DOS/4G")) {
        _dos_setvect(7, (void __far *)__int7);
        info->has_87 = 1;
        info->msw_bits |= EMULATE_87;
        active = enable_emulation(control_in_eax(control_register() | EMULATE_87), 1);
        dos_version(0x30);
        hooked = active;
    }
    return 0;
}

Byte __unhook387(ExtenderInfo __far *);
#pragma aux __unhook387 "*";
Byte __unhook387(ExtenderInfo __far *info)
{
    if (has_wgod_emu) {
        WINDOWS_87(0x21, 0, 0, code_segment());
        WINDOWS_87(0x1f, 0, 0, 0);
        return 1;
    }
    if (hooked) {
        info->has_87 = 0;
        info->msw_bits &= ~EMULATE_87;
        set_control_register(control_register() & ~EMULATE_87);
        dos_version(0x30);
    }
    return 0;
}
