/* Gravis port initialization, DOS vectors and DMA channels. */
#ifndef EPB_GF1_SYSTEM_H
#define EPB_GF1_SYSTEM_H

#include "gf1drv.h"

/* The environment reader narrows IRQ and DMA selectors to bytes. EPB
 * performs the flat-address lookup before rejecting unsupported entries.
 * Keep the actual 16-IRQ and 8-DMA layouts, with no extra range clamp. */
#define GF1_LATCH(table, selector) \
    (*(unsigned char *)((unsigned long)(table) + (unsigned)(selector)))

/* TIMER updates the low byte. GF1ISR owns the full register shadow. */
extern int gf1_adlib_control;
extern unsigned char gf1_adlib_control_byte;
#pragma aux gf1_adlib_control_byte "_gf1_adlib_control";
extern unsigned short gf1_midi_control, gf1_midi_data;
extern volatile unsigned char gf1_irq, midi_irq;
extern volatile unsigned short gf1_semaphore, gf1_flags;
extern unsigned short gf1_status_register;
extern unsigned char gf1_dma_latch[], gf1_channel_out, gf1_channel_in;

typedef void (__interrupt __far *gf1_isr)(void);
void __interrupt gf1_irq_service(void);
void __interrupt midi_irq_service(void);
void os_set_irq(int irq, gf1_isr handler);
void os_unset_irq(int irq);

typedef int (*gf1_handler)(int);
extern int gf1_add_dma_handler(gf1_handler fn);

typedef int (*gf1_timer_handler)(void);
extern int gf1_add_timer_handler(int timer, gf1_timer_handler handler);

void os_init_channel(int which, int channel);
void os_pgm_dma(int which, unsigned long length, unsigned short mode,
                unsigned short page, unsigned short offset);
void os_stop_dma(int which);

int gf1_init_ports(int base);
void gf1_init_semaphores(void);
void gf1_isr_init(void);
int gf1_asm_init(void);
void gf1_delay(void);
void process_interrupt(void);
void process_midi_interrupt(void);
#endif
