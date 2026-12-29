/* EPB's Gravis UltraSound ports and register ABI. See the GF1 source
 * provenance in docs/BUILD-SOURCE-REFERENCES.md. */
#ifndef EPB_GF1_DRIVER_H
#define EPB_GF1_DRIVER_H

/* The SDK used both far data and 16:32 pointers. Watcom emits an empty
 * FAR_DATA segment and paragraph-aligns _BSS for these declarations. */
typedef unsigned char __far gf1_sample;
typedef unsigned char __far *gf1_sample_ptr;

extern unsigned short gf1_page_register, gf1_register_select, gf1_data_low;
extern unsigned short gf1_data_high, gf1_mix_control, gf1_dram_io;
extern volatile unsigned short gf1_voices;

extern int inp(unsigned);
extern int outp(unsigned, int);
extern unsigned outpw(unsigned, unsigned);
extern void gf1_enter1(void);
extern void gf1_leave(void);

int gf1_detect_card(unsigned short base);
long convert_to_16bit(long addr);
unsigned char gf1_peek(unsigned long address);
void gf1_poke(unsigned long address, unsigned char value);
void gf1_poke_block(unsigned char *source, unsigned long address, unsigned long length,
                    unsigned char control);
unsigned char gf1_good_dram(unsigned long address);

#endif
