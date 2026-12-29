/* The exception handler captures the general registers and selectors in
 * this order. The instruction pointer lives outside the 48-byte snapshot. */
#ifndef MC_DIAG_H
#define MC_DIAG_H

typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;

union mc_eflags {
    uint32 value;
    struct { uint8 low, high, pad0, pad1; } bytes;
};

struct mc_register_snapshot {
    uint32 eax, ebx, ecx, edx, esi, edi, ebp, esp;
    uint16 cs, ds, es, fs, gs, ss;
    volatile union mc_eflags flags;
};
typedef char snapshot_size_check[sizeof(struct mc_register_snapshot) == 48 ? 1 : -1];

extern struct mc_register_snapshot mc_registers;
extern uint32 mc_exception_number, mc_exception_ip;
extern uint16 mc_exception_cs;

char *mc_selector_description(uint32);
#pragma aux mc_selector_description modify exact [eax]
void __pascal mc_set_source(const char *, uint32);
#pragma aux (__pascal) mc_set_source modify exact [eax ebx ecx edx]
int __cdecl mc_console_printf(const char *, ...);
#pragma aux (__cdecl) mc_console_printf modify exact [eax ecx edx]
void mc_dump_registers(void);
#pragma aux mc_dump_registers modify exact [eax]

#endif
