// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "artio.h"
#include "palettes.h"

extern short lot7p_network_ready, lot7p_input_ready;
extern unsigned char lot7p_network_mode, lot7p_input_device;

/* A packed 32-bit offset followed by the 16-bit code selector. */
typedef void __far *vector_address;
typedef char vector_size[sizeof(vector_address) == 6 ? 1 : -1];
extern vector_address lot7p_saved_timer, lot7p_saved_keyboard, lot7p_saved_divide;

extern void lot7p_shutdown_serial(void);
extern void lot7p_shutdown_ipx(void);
extern void lot7p_shutdown_input(void);
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]
extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void lot7p_release_memory(void *);
#pragma aux lot7p_release_memory modify exact [eax]
extern void pit_out(unsigned, unsigned);
#pragma aux pit_out = "out dx, al" parm [edx] [eax] modify exact [eax edx]

void lot7p_engine_shutdown(void)
{
    if (lot7p_network_ready > 0) {
        if (lot7p_network_mode >= 1 && lot7p_network_mode <= 4)
            lot7p_shutdown_serial();
        if (lot7p_network_mode >= 5)
            lot7p_shutdown_ipx();
    }
    if (lot7p_input_device == 2 && lot7p_input_ready == 2)
        lot7p_shutdown_input();

    /* Restore the timer and keyboard handlers, clear the BIOS modifier
       bits, then restore the divide handler with interrupts masked. */
    lot7p_runtime_set_interrupt_vector(8, lot7p_saved_timer);
    lot7p_runtime_set_interrupt_vector(9, lot7p_saved_keyboard);
    *(volatile unsigned char *)0x417 &= 0xf0;
    *(volatile unsigned char *)0x418 &= 0xfc;
    lot7p_disable_interrupts();
    lot7p_runtime_set_interrupt_vector(0, lot7p_saved_divide);
    lot7p_enable_interrupts();

    /* PIT channel 0, square wave, divisor 65535. */
    pit_out(0x43, 0x36);
    pit_out(0x40, 0xff);
    pit_out(0x40, 0xff);
    if (lot7p_archive_handle != -1)
        lot7p_close_handle(lot7p_archive_handle);
    if (lot7p_translucency.table)
        lot7p_release_memory(lot7p_translucency.table);
    if (lot7p_cache_base)
        lot7p_release_memory((void *)lot7p_cache_base);
}
