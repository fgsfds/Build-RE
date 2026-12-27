/* Gravis UltraSound ports and entry points used in Deer 1.06. */
#ifndef DEER_GF1_DRIVER_H
#define DEER_GF1_DRIVER_H

/* The SDK used both far data and 16:32 pointers. Watcom emits an empty
 * FAR_DATA segment and paragraph-aligns _BSS for these declarations. */
typedef unsigned char __far gf1_sample;
typedef unsigned char __far *gf1_sample_ptr;

extern unsigned short gf1_page_register, gf1_register_select, gf1_data_low;
extern unsigned short gf1_data_high, gf1_mix_control;
extern volatile unsigned short gf1_voices;
extern unsigned char gf1_adlib_control;

typedef int (*gf1_timer_handler)(void);
extern int gf1_add_timer_handler(int timer, gf1_timer_handler handler);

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
