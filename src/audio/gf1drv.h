/* Gravis UltraSound ports and entry points used in Deer 1.06. */
#ifndef DEER_GF1_DRIVER_H
#define DEER_GF1_DRIVER_H

extern unsigned short gf1_page_register, gf1_register_select, gf1_data_low;
extern unsigned short gf1_data_high, gf1_mix_control;
extern int inp(unsigned);
extern int outp(unsigned, int);
extern unsigned outpw(unsigned, unsigned);
extern void gf1_enter1(void);
extern void gf1_leave(void);

/* The semaphore protects deferred requests while IF is clear. */
extern void save_flags(void);
#pragma aux save_flags = \
    "pushf" \
    "cli" \
    modify exact [];
extern void restore_flags(void);
#pragma aux restore_flags = \
    "popf" \
    modify exact [];

long convert_to_16bit(long addr);

#endif
