/* Gravis UltraSound ports and entry points used in Deer 1.06. */
#ifndef DEER_GF1_DRIVER_H
#define DEER_GF1_DRIVER_H

/* The SDK used both far data and 16:32 pointers. Watcom emits an empty
 * FAR_DATA segment and paragraph-aligns _BSS for these declarations. */
typedef unsigned char __far gf1_sample;
typedef unsigned char __far *gf1_sample_ptr;

extern unsigned short gf1_page_register, gf1_register_select, gf1_data_low;
extern unsigned short gf1_data_high, gf1_mix_control, gf1_dram_io;
extern volatile unsigned short gf1_voices;
extern unsigned char gf1_adlib_control;
extern volatile unsigned char gf1_irq, midi_irq;
extern volatile unsigned short gf1_semaphore, gf1_flags;
extern unsigned short gf1_status_register;

typedef int (*gf1_handler)(int);
extern int gf1_add_dma_handler(gf1_handler fn);

typedef int (*gf1_timer_handler)(void);
extern int gf1_add_timer_handler(int timer, gf1_timer_handler handler);

extern int inp(unsigned);
extern int outp(unsigned, int);
extern unsigned outpw(unsigned, unsigned);
extern void gf1_enter1(void);
extern void gf1_leave(void);

/* Keep the default Watcom register convention at interrupt exclusion.
 * The semaphore protects deferred requests while IF is clear. */
extern void disable_interrupts(void);
#pragma aux disable_interrupts = \
    "cli" \
    modify exact [];
extern void save_flags(void);
#pragma aux save_flags = \
    "pushf" \
    "cli" \
    modify [];
extern void restore_flags(void);
#pragma aux restore_flags = \
    "popf" \
    modify [];

void os_init_channel(int which, int channel);
void os_pgm_dma(int which, unsigned long length, unsigned short mode,
                unsigned short page, unsigned short offset);
void os_stop_dma(int which);

void gf1_delay(void);
void process_interrupt(void);
void process_midi_interrupt(void);
long convert_to_16bit(long addr);
unsigned char gf1_peek(unsigned long address);
void gf1_poke(unsigned long address, unsigned char value);
void gf1_poke_block(unsigned char *source, unsigned long address, unsigned long length,
                    unsigned char control);
unsigned char gf1_good_dram(unsigned long address);
int gf1_mem_init(void);
unsigned long gf1_mem_largest_avail(void);

#endif
